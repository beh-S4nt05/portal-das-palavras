"""Casos de regressão das falhas concretas identificadas na auditoria V2.3."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Event, Lock
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.bible_metadata import VERSE_COUNTS, valid_reference
from app.contracts import BibleReference, Card, ExtraGenerationRequest, Theme
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.gemini import GenerationUnavailable, validate_card_ptbr
from app.storage import Generation, Wallet, make_session_factory, now_utc


@pytest.fixture
def sessions(tmp_path):
    return make_session_factory(f"sqlite:///{tmp_path / 'hardening.db'}", create_schema=True)


def credito(sessions, balance=50, user="u"):
    with sessions() as db, db.begin():
        db.add(Wallet(identity_id=user, balance=balance, reserved=0))


def test_versificacao_66_livros_e_1189_capitulos():
    assert len(VERSE_COUNTS) == 66
    assert sum(map(len, VERSE_COUNTS.values())) == 1189
    assert sum(sum(v) for v in VERSE_COUNTS.values()) == 31102
    assert valid_reference("PSA", 119, 176)
    assert valid_reference("PSA", 23, 6)
    assert not valid_reference("PSA", 23, 7)
    assert not valid_reference("GEN", 51, 1)
    assert not valid_reference("ZZZ", 1, 1)


@pytest.mark.parametrize("book,chapter,verse", [
    ("ZZZ", 99999, 99999), ("PSA", 23, 7), ("GEN", 1, 32),
    ("REV", 23, 1), ("GEN", 1, 1_000), ("GEN", 0, 1),
])
def test_referencia_inexistente_rejeitada_antes_de_geracao(book, chapter, verse):
    with pytest.raises(ValidationError):
        BibleReference(book_code=book, chapter=chapter, verse=verse)


@pytest.mark.parametrize("text", [
    "Be brave and trust in God every day of your life.",
    "Hope is the strength that carries us through the hardest day.",
    "The path is long but you are never alone in your journey.",
])
def test_card_rejeita_ingles_sem_palavras_chave_antigas(text):
    obj = extra_fallback(Theme.coragem).model_copy(update={"reflection_pt": text})
    with pytest.raises(GenerationUnavailable):
        validate_card_ptbr(obj)


def test_texto_ptbr_original_continua_aceito():
    validate_card_ptbr(extra_fallback(Theme.esperanca))


def test_limite_por_identidade_em_mais_de_20_geracoes(sessions):
    credito(sessions, 40)
    now = datetime(2026, 11, 24, 15, tzinfo=timezone.utc)
    class Gerador:
        def generate(self, theme, reference=None):
            return extra_fallback(theme)
    svc = PortalBusinessService(sessions, generator=Gerador(), clock=lambda: now)
    keys = [uuid4() for _ in range(20)]
    for key in keys:
        assert svc.extra("u", key, ExtraGenerationRequest(theme=Theme.paz)).state == "PENDING"
    assert svc.extra("u", keys[0], ExtraGenerationRequest(theme=Theme.paz)).state == "PENDING"
    with pytest.raises(HTTPException) as e:
        svc.extra("u", uuid4(), ExtraGenerationRequest(theme=Theme.paz))
    assert e.value.status_code == 429 and e.value.detail["code"] == "RATE_LIMITED"
    assert svc.wallet("u").reserved == 20


def test_claim_exclusivo_entre_duas_instancias_e_sem_dupla_chamada(sessions):
    credito(sessions, 2)
    entrou, liberar = Event(), Event()
    class GeradorLento:
        def __init__(self):
            self.calls = 0
            self.lock = Lock()
        def generate(self, theme, reference=None):
            with self.lock:
                self.calls += 1
            entrou.set()
            assert liberar.wait(4), "Teste bloqueado ao chamar o modelo"
            return extra_fallback(theme)
    provider = GeradorLento()
    svc_a = PortalBusinessService(sessions, generator=provider)
    svc_b = PortalBusinessService(sessions, generator=provider)
    op = svc_a.extra("u", uuid4(), ExtraGenerationRequest(theme=Theme.paz))
    with ThreadPoolExecutor(max_workers=2) as executor:
        futuro = executor.submit(svc_a.process_generation, op.generation_id)
        assert entrou.wait(4), "O primeiro worker não chamou o provedor"
        duplicada = executor.submit(svc_b.process_generation, op.generation_id).result(timeout=4)
        assert duplicada.state == "PENDING" and duplicada.charged_credits == 0
        liberar.set()
        feita = futuro.result(timeout=4)
    assert feita.state == "SUCCEEDED"
    assert provider.calls == 1
    assert svc_b.process_generation(op.generation_id).state == "SUCCEEDED"
    assert provider.calls == 1
    assert svc_b.wallet("u").balance == 1
    assert svc_b.wallet("u").reserved == 0


def test_recupera_reserva_interrompida_sem_nova_chamada(sessions):
    credito(sessions, 1)
    class Gerador:
        calls = 0
        def generate(self, theme, reference=None):
            self.calls += 1
            return extra_fallback(theme)
    fake = Gerador()
    svc = PortalBusinessService(sessions, generator=fake)
    op = svc.extra("u", uuid4(), ExtraGenerationRequest(theme=Theme.esperanca))
    with sessions() as db, db.begin():
        row = db.get(Generation, str(op.generation_id))
        row.state = "PROCESSING"
        row.processing_started_at = now_utc() - timedelta(minutes=10)
    assert svc.fail_stalled_generations(timeout_seconds=300) == 1
    assert svc.fail_stalled_generations(timeout_seconds=300) == 0
    assert svc.wallet("u").balance == 1
    assert svc.wallet("u").reserved == 0
    assert svc.process_generation(op.generation_id).state == "FAILED"
    assert fake.calls == 0


def test_sem_gerador_nunca_reduz_saldo_apos_claim(sessions):
    credito(sessions, 2)
    svc = PortalBusinessService(sessions, generator=lambda: None)
    op = svc.extra("u", uuid4(), ExtraGenerationRequest(theme=Theme.paz))
    assert svc.process_generation(op.generation_id).state == "FAILED"
    assert svc.wallet("u").balance == 2
    assert svc.wallet("u").reserved == 0


def test_limita_criacao_de_checkout_sem_duplicar_pedidos(sessions):
    from app.domain_service import PortalBusinessService
    class Pagamento:
        merchant_code = "RECEBEDOR_DE_TESTE"
        def create(self, order_id, cents, product_id):
            return {"id": "checkout-"+order_id, "checkout_reference": order_id,
                    "merchant_code": self.merchant_code, "currency": "BRL",
                    "amount": str(cents / 100),
                    "hosted_checkout_url": "https://checkout.sumup.com/pay/"+order_id}
    svc = PortalBusinessService(sessions, payment_gateway=Pagamento())
    ids = [uuid4() for _ in range(10)]
    for k in ids:
        resposta = svc.create_checkout("u", k, "creditos_5")
        assert resposta["status"] == "PENDING"
    # Requisição idempotente antiga não abre outro checkout.
    assert svc.create_checkout("u", ids[0], "creditos_5")["status"] == "PENDING"
    with pytest.raises(HTTPException) as exc:
        svc.create_checkout("u", uuid4(), "creditos_5")
    assert exc.value.status_code == 429
    assert exc.value.detail["code"] == "RATE_LIMITED"


def test_payload_http_rejeita_capitulo_ou_versiculo_inexistentes(sessions):
    from fastapi.testclient import TestClient
    from app.main import app, authenticate, service, Principal
    svc = PortalBusinessService(sessions, generator=object())
    app.dependency_overrides[authenticate] = lambda: Principal(identity_id="teste")
    app.dependency_overrides[service] = lambda: svc
    try:
        with TestClient(app) as client:
            for ref in [
                {"book_code": "GEN", "chapter": 1, "verse": 32},
                {"book_code": "ZZZ", "chapter": 99999, "verse": 99999},
            ]:
                response = client.post("/v1/generations/extra", json={"theme":"paz", "reference":ref},
                                       headers={"Idempotency-Key": str(uuid4())})
                assert response.status_code == 422
                assert response.json()["code"] == "VALIDATION_FAILED"
    finally:
        app.dependency_overrides.clear()
