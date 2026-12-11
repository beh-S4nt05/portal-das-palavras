from datetime import date, datetime, timezone
from uuid import uuid4
from fastapi.testclient import TestClient
from app import main
from app.contracts import ApiError, WalletResponse, DailyInspiration, Card, BibleReference

client=TestClient(main.app)

def test_api_falha_fechada_sem_autenticacao():
    for url in ['/v1/wallet','/v1/wallet/transactions','/v1/purchases/packages']:
        response=client.get(url)
        assert response.status_code == 503
        assert response.json()['code'] == 'GENERATION_UNAVAILABLE'
        assert response.json()['message'].startswith('Não foi')

def test_fake_servico_nao_concede_creditos_reais():
    class FakeService:
        def wallet(self, identity):
            return WalletResponse(balance=5,reserved=1,available=4,synced_at=datetime.now(timezone.utc))
        def daily(self, identity):
            return DailyInspiration(date=date(2026,11,19),source='local_fallback',cost_credits=0,
                reused=False,card=Card(id='c1',theme='paz',title_pt='Paz',message_pt='Mensagem de exemplo.',
                reflection_pt='Reflexão de exemplo.',question_pt='Como está seu dia?',
                reference=BibleReference(book_code='PSA',chapter=23,verse=1)))
    fake=FakeService()
    main.app.dependency_overrides[main.authenticate] = lambda: main.Principal(identity_id='teste')
    main.app.dependency_overrides[main.service] = lambda: fake
    try:
        assert client.get('/v1/wallet').json()['available'] == 4
        r=client.post('/v1/daily/refresh')
        assert r.status_code == 200
        assert r.json()['cost_credits'] == 0
        assert r.json()['card']['message_pt'].startswith('Mensagem')
    finally:
        main.app.dependency_overrides.clear()

def test_modelos_recusam_saldo_inconsistente():
    try:
        WalletResponse(balance=1,reserved=1,available=1,synced_at=datetime.now(timezone.utc))
        assert False, 'Saldo incoerente deveria ser rejeitado'
    except ValueError:
        pass
