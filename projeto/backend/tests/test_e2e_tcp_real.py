"""E2E real de API: socket HTTP/TCP + Uvicorn + FastAPI + SQLite + provedores de TESTE.

Nenhuma conta real Gemini/SumUp participa; identidade injetada EXCLUSIVAMENTE em fixture.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Thread
import socket
import time
from uuid import uuid4

import httpx
import pytest
import uvicorn
from fastapi import Header
from sqlalchemy import select

from app.main import app, authenticate, service, Principal
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.storage import LedgerEntry, make_session_factory

class GeradorE2E:
    def __init__(self): self.calls=0
    def generate(self,theme,reference=None):
        self.calls+=1
        return extra_fallback(theme)

class PagamentoE2E:
    merchant_code='SUMUP_SIMULADO'
    def __init__(self):self.payments={};self.status='PENDING';self.calls=0
    def create(self,order_id,cents,product_id):
        self.calls+=1
        ident='checkout-'+order_id
        result={'id':ident,'checkout_reference':order_id,'merchant_code':self.merchant_code,
                'currency':'BRL','amount':cents/100,'hosted_checkout_url':'https://checkout.sumup.com/pay/'+ident}
        self.payments[ident]=result
        return result
    def retrieve(self,checkout_id): return {**self.payments[checkout_id],'status':self.status}
    def find_by_reference(self,purchase_id):
        return next((x for x in self.payments.values() if x['checkout_reference']==purchase_id),None)

@pytest.fixture
def servidor_tcp(tmp_path):
    db_path=tmp_path/'e2e.db'
    sessions=make_session_factory('sqlite:///'+str(db_path),create_schema=True)
    payment=PagamentoE2E();generator=GeradorE2E()
    svc=PortalBusinessService(sessions,generator=generator,payment_gateway=payment,
                              clock=lambda:datetime(2026,11,24,15,tzinfo=timezone.utc))
    def test_identity(x_test_identity:str=Header(default='pessoa-a',alias='X-Test-Identity')):
        return Principal(identity_id=x_test_identity)
    app.dependency_overrides[authenticate]=test_identity
    app.dependency_overrides[service]=lambda:svc
    listener=socket.socket(); listener.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
    listener.bind(('127.0.0.1',0));listener.listen(128)
    port=listener.getsockname()[1]
    config=uvicorn.Config(app,host='127.0.0.1',port=port,log_level='error',lifespan='off',access_log=False)
    server=uvicorn.Server(config)
    thread=Thread(target=server.run,kwargs={'sockets':[listener]},daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started: break
            time.sleep(0.03)
        if not server.started: pytest.fail('Uvicorn não iniciou em socket local')
        with httpx.Client(base_url=f'http://127.0.0.1:{port}',timeout=10) as client:
            yield client,sessions,svc,payment,generator,db_path
    finally:
        server.should_exit=True
        thread.join(timeout=6)
        listener.close()
        app.dependency_overrides.clear()
        assert not thread.is_alive(), 'Servidor de teste não encerrou'


def esperar_geracao(client,ident):
    for _ in range(50):
        obj=client.get('/v1/generations/'+ident).json()
        if obj['state']!='PENDING':return obj
        time.sleep(0.03)
    pytest.fail('Geração não finalizou no período do teste')


def test_e2e_compra_confirmada_creditos_geracao_e_persistencia(servidor_tcp):
    client,sessions,svc,gateway,generator,db_path=servidor_tcp
    daily=client.post('/v1/daily/refresh');assert daily.status_code==200
    assert daily.json()['cost_credits']==0
    assert client.post('/v1/daily/refresh').json()['reused'] is True
    packages=client.get('/v1/purchases/packages').json()['items']
    assert [(p['credits'],p['price_cents']) for p in packages]==[(5,450),(15,1100),(30,2400)]
    key=str(uuid4()); order=client.post('/v1/purchases/checkout',json={'product_id':'creditos_15'},headers={'Idempotency-Key':key})
    assert order.status_code==200,order.text
    purchase=order.json();assert purchase['price_cents']==1100
    assert client.post('/v1/purchases/checkout',json={'product_id':'creditos_15'},headers={'Idempotency-Key':key}).json()==purchase
    assert gateway.calls==1
    verify_data={'provider':'sumup','purchase_id':purchase['purchase_id']}
    assert client.post('/v1/purchases/verify',json=verify_data,headers={'Idempotency-Key':str(uuid4())}).json()['status']=='PENDING'
    assert client.get('/v1/wallet').json()['balance']==0
    gateway.status='PAID'
    verified=client.post('/v1/purchases/verify',json=verify_data,headers={'Idempotency-Key':str(uuid4())})
    assert verified.status_code==200 and verified.json()['credits_granted']==15
    assert client.post('/v1/purchases/verify',json=verify_data,headers={'Idempotency-Key':str(uuid4())}).json()['credits_granted']==15
    assert client.get('/v1/wallet').json()['available']==15
    gen_key=str(uuid4())
    created=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':gen_key})
    assert created.status_code==202,created.text
    result=esperar_geracao(client,created.json()['generation_id'])
    assert result['state']=='SUCCEEDED' and result['charged_credits']==1
    assert result['card']['theme']=='paz'
    retry=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':gen_key})
    assert retry.json()['generation_id']==created.json()['generation_id']
    assert generator.calls==1
    assert client.get('/v1/wallet').json()['balance']==14
    events=client.get('/v1/wallet/transactions').json()['items']
    assert sorted(x['delta'] for x in events)==[-1,15]
    # Cria outro serviço e engine contra a mesma base gravada: prova persistência após reinicialização.
    sessions_after=make_session_factory('sqlite:///'+str(db_path),create_schema=False)
    after=PortalBusinessService(sessions_after)
    assert after.wallet('pessoa-a').balance==14
    assert len(after.transactions('pessoa-a',None,25).items)==2
    assert client.get('/v1/wallet',headers={'X-Test-Identity':'pessoa-b'}).json()['balance']==0
    assert client.get('/v1/generations/'+created.json()['generation_id'],headers={'X-Test-Identity':'pessoa-b'}).status_code==404


def test_e2e_saldo_zero_erro_contratado_e_falha_segura(servidor_tcp):
    client,sessions,svc,gateway,generator,_=servidor_tcp
    res=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':str(uuid4())})
    assert res.status_code==409
    data=res.json();assert data['code']=='INSUFFICIENT_CREDITS' and data['request_id']
    assert client.get('/v1/wallet').json()['balance']==0
    assert client.get('/v1/wallet/transactions').json()['items']==[]
    assert gateway.calls==0 and generator.calls==0
    bad=client.post('/v1/purchases/checkout',json={'product_id':'pacote-falso'},headers={'Idempotency-Key':str(uuid4())})
    assert bad.status_code==422 and bad.json()['code']=='VALIDATION_FAILED'


def test_e2e_concorrencia_geracoes_sem_saldo_negativo(servidor_tcp):
    client,sessions,svc,gateway,generator,_=servidor_tcp
    order=client.post('/v1/purchases/checkout',json={'product_id':'creditos_5'},headers={'Idempotency-Key':str(uuid4())}).json()
    gateway.status='PAID'
    resp=client.post('/v1/purchases/verify',json={'provider':'sumup','purchase_id':order['purchase_id']},headers={'Idempotency-Key':str(uuid4())})
    assert resp.status_code==200
    def send(_):
        with httpx.Client(base_url=str(client.base_url),timeout=10) as concurrent:
            return concurrent.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':str(uuid4())})
    with ThreadPoolExecutor(max_workers=10) as pool:
        responses=list(pool.map(send,range(10)))
    assert all(r.status_code in {202,409} for r in responses),[(r.status_code,r.text[:200]) for r in responses]
    succ=[r for r in responses if r.status_code==202]
    assert len(succ)==5
    for r in succ: assert esperar_geracao(client,r.json()['generation_id'])['state']=='SUCCEEDED'
    assert client.get('/v1/wallet').json()['balance']==0
    with sessions() as db:
        items=db.scalars(select(LedgerEntry)).all()
        assert sorted(x.delta for x in items)==[-1,-1,-1,-1,-1,5]
