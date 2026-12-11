from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from app.main import app, authenticate, service, Principal
from app.contracts import Theme
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.storage import Wallet, make_session_factory


class Gerador:
    def generate(self, theme, reference=None):
        return extra_fallback(theme)


@pytest.fixture
def client(tmp_path):
    factory = make_session_factory("sqlite:///"+str(tmp_path/"portal.db"), create_schema=True)
    with factory() as db, db.begin():
        db.add(Wallet(identity_id="usuario-validado",balance=1,reserved=0))
    engine = PortalBusinessService(factory, generator=Gerador())
    app.dependency_overrides[authenticate] = lambda: Principal(identity_id="usuario-validado")
    app.dependency_overrides[service] = lambda:engine
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_renovacao_gratuita_por_http(client):
    primeiro=client.post('/v1/daily/refresh')
    segundo=client.post('/v1/daily/refresh')
    assert primeiro.status_code==200 and segundo.status_code==200
    assert primeiro.json()['cost_credits']==0
    assert segundo.json()['reused'] is True
    assert client.get('/v1/wallet').json()['balance']==1


def test_geracao_extra_idempotente_por_http(client):
    key=str(uuid4())
    headers={'Idempotency-Key':key}
    body={'theme':'paz'}
    post=client.post('/v1/generations/extra',json=body,headers=headers)
    assert post.status_code==202
    gen=client.get(f"/v1/generations/{post.json()['generation_id']}")
    assert gen.status_code==200 and gen.json()['state']=='SUCCEEDED'
    assert client.get('/v1/wallet').json()['balance']==0
    retry=client.post('/v1/generations/extra',json=body,headers=headers)
    assert retry.status_code==200 and retry.json()['charged_credits']==1
    empty=client.post('/v1/generations/extra',json=body,headers={'Idempotency-Key':str(uuid4())})
    assert empty.status_code==409 and empty.json()['code']=='INSUFFICIENT_CREDITS'
    assert client.get('/v1/wallet').json()['balance']==0


def test_checkout_falha_fechada_sem_integracao(client):
    packages=client.get('/v1/purchases/packages')
    assert [(x['credits'],x['price_cents']) for x in packages.json()['items']]==[(5,450),(15,1100),(30,2400)]
    checkout=client.post('/v1/purchases/checkout',json={'product_id':'creditos_5'},headers={'Idempotency-Key':str(uuid4())})
    assert checkout.status_code==503
    assert client.get('/v1/wallet').json()['balance']==1


def test_erro_nao_revela_dados_internos(client):
    wrong=client.post('/v1/generations/extra',json={'theme':'nao_existe'},headers={'Idempotency-Key':str(uuid4())})
    assert wrong.status_code==422
    assert wrong.json()['code']=='VALIDATION_FAILED'
    assert 'traceback' not in str(wrong.json()).lower()
