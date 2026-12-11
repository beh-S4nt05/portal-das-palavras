"""Testes funcionais de rotas, erros, autonomia por identidade e persistência."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4
import pytest
from fastapi import Header
from fastapi.testclient import TestClient
from sqlalchemy import select
from app.main import app, authenticate, service, Principal
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.contracts import Theme
from app.storage import Wallet, LedgerEntry, make_session_factory

class Gerador:
    def __init__(self): self.calls=0;self.fail=False
    def generate(self,theme,reference=None):
        self.calls+=1
        if self.fail: raise __import__('app.gemini',fromlist=['GenerationUnavailable']).GenerationUnavailable('falha simulada')
        return extra_fallback(theme)

@pytest.fixture
def ambiente(tmp_path):
    sessions=make_session_factory("sqlite:///"+str(tmp_path/"funcional.db"),create_schema=True)
    now=[datetime(2026,11,24,5,tzinfo=timezone.utc)]
    generator=Gerador()
    svc=PortalBusinessService(sessions,generator=generator,clock=lambda:now[0])
    def identidade(x_test_identity:str=Header(default="pessoa-a",alias="X-Test-Identity")):
        return Principal(identity_id=x_test_identity)
    app.dependency_overrides[authenticate]=identidade
    app.dependency_overrides[service]=lambda:svc
    try:
        with TestClient(app) as client: yield client,sessions,svc,now,generator
    finally: app.dependency_overrides.clear()


def test_dia_novo_gera_nova_inspiracao_sem_custo(ambiente):
    client,sessions,svc,now,_=ambiente
    same1=client.post('/v1/daily/refresh').json()
    same2=client.post('/v1/daily/refresh').json()
    assert same1['date']==same2['date']
    assert same1['reused'] is False and same2['reused'] is True
    now[0]+=timedelta(days=1)
    new=client.post('/v1/daily/refresh').json()
    assert new['date']!=same1['date'] and new['reused'] is False
    assert client.get('/v1/wallet').json()['balance']==0
    assert client.get('/v1/wallet/transactions').json()['items']==[]


def test_carteiras_isoladas_por_identidade(ambiente):
    client,sessions,svc,now,_=ambiente
    with sessions() as db,db.begin(): db.add(Wallet(identity_id="pessoa-a",balance=2,reserved=0))
    assert client.get('/v1/wallet').json()['balance']==2
    assert client.get('/v1/wallet',headers={'X-Test-Identity':'pessoa-b'}).json()['balance']==0
    key=str(uuid4())
    generated=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':key})
    gen_id=generated.json()['generation_id']
    assert client.get('/v1/generations/'+gen_id,headers={'X-Test-Identity':'pessoa-b'}).status_code==404
    assert client.get('/v1/wallet').json()['balance']==1
    assert client.get('/v1/wallet',headers={'X-Test-Identity':'pessoa-b'}).json()['balance']==0


def test_geracao_com_mesma_chave_e_outro_payload_recusada(ambiente):
    client,sessions,svc,now,_=ambiente
    with sessions() as db,db.begin(): db.add(Wallet(identity_id="pessoa-a",balance=3,reserved=0))
    key=str(uuid4())
    first=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':key})
    assert first.status_code==202
    bad=client.post('/v1/generations/extra',json={'theme':'coragem'},headers={'Idempotency-Key':key})
    assert bad.status_code==409 and bad.json()['code']=='CONFLICT'
    assert client.get('/v1/wallet').json()['balance']==2


def test_geracao_falha_devolve_reserva(ambiente):
    client,sessions,svc,now,generator=ambiente
    with sessions() as db,db.begin(): db.add(Wallet(identity_id="pessoa-a",balance=1,reserved=0))
    generator.fail=True
    requested=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':str(uuid4())})
    assert requested.status_code==202
    result=client.get('/v1/generations/'+requested.json()['generation_id']).json()
    assert result['state']=='FAILED' and result['charged_credits']==0
    assert client.get('/v1/wallet').json()['available']==1
    with sessions() as db: assert db.scalars(select(LedgerEntry)).all()==[]


@pytest.mark.parametrize('value', ['a','-1','2.8','9999999999999999'])
def test_paginacao_invalida_recusada(ambiente,value):
    client,*_=ambiente
    response=client.get('/v1/wallet/transactions',params={'cursor':value})
    assert response.status_code==422 and response.json()['code']=='VALIDATION_FAILED'


@pytest.mark.parametrize('limit',[0,-1,101])
def test_limite_fora_do_intervalo_recusado(ambiente,limit):
    client,*_=ambiente
    response=client.get('/v1/wallet/transactions',params={'limit':limit})
    assert response.status_code==422


def test_validacao_http_de_metodo_e_header(ambiente):
    client,*_=ambiente
    no_key=client.post('/v1/generations/extra',json={'theme':'paz'})
    assert no_key.status_code==422
    bad_uuid=client.post('/v1/generations/extra',json={'theme':'paz'},headers={'Idempotency-Key':'invalid'})
    assert bad_uuid.status_code==422
    wrong=client.get('/v1/daily/refresh')
    assert wrong.status_code==405
