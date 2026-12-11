from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from app.contracts import ExtraGenerationRequest, Theme, PurchaseVerifyRequest
from app.domain_service import PortalBusinessService
from app.editorial import extra_fallback
from app.gemini import GenerationUnavailable
from app.storage import LedgerEntry, Purchase, Wallet, make_session_factory


class FakeGemini:
    def __init__(self, fail=False):
        self.calls = 0
        self.fail = fail

    def generate(self, theme, reference=None):
        self.calls += 1
        if self.fail:
            raise GenerationUnavailable("offline")
        return extra_fallback(theme)


class FakeSumup:
    merchant_code = "MERCHANT_TEST"
    def __init__(self):
        self.calls = 0
        self.status = "PENDING"
        self.checkout_by_id = {}

    def create(self, purchase_id, price_cents, product_id):
        self.calls += 1
        id_ = "checkout-" + purchase_id
        self.checkout_by_id[id_] = (purchase_id, price_cents)
        return {"id": id_, "checkout_reference":purchase_id, "merchant_code":self.merchant_code,
                "currency":"BRL", "amount": price_cents/100,
                "hosted_checkout_url": "https://checkout.sumup.com/pay/"+purchase_id}

    def retrieve(self, checkout_id):
        purchase_id, price = self.checkout_by_id[checkout_id]
        return {"id":checkout_id,"checkout_reference":purchase_id,
                "merchant_code":self.merchant_code,"currency":"BRL","amount": price/100,
                "status":self.status}


@pytest.fixture
def env(tmp_path):
    sessions = make_session_factory("sqlite:///" + str(tmp_path / "test.db"), create_schema=True)
    generator = FakeGemini()
    payments = FakeSumup()
    now = datetime(2026, 11, 24, 15, tzinfo=timezone.utc)
    service = PortalBusinessService(sessions, generator=generator, payment_gateway=payments,
                                    clock=lambda:now)
    return service, sessions, generator, payments


def fund(sessions, identity="usuario", amount=4):
    with sessions() as db, db.begin():
        db.add(Wallet(identity_id=identity, balance=amount, reserved=0))


def test_diaria_gratuita_persistente_e_idempotente(env):
    service, sessions, _, _ = env
    first = service.daily("u")
    second = service.daily("u")
    assert first.cost_credits == second.cost_credits == 0
    assert not first.reused and second.reused
    assert first.card == second.card
    assert service.wallet("u").balance == 0


def test_geracao_reserva_processa_e_debita_so_uma_vez(env):
    service, sessions, generator, _ = env
    fund(sessions)
    key = uuid4()
    data = ExtraGenerationRequest(theme=Theme.paz)
    first = service.extra("usuario", key, data)
    assert first.state == "PENDING" and first.charged_credits == 0
    assert service.wallet("usuario").reserved == 1
    assert service.extra("usuario", key, data).generation_id == first.generation_id
    complete = service.process_generation(first.generation_id)
    assert complete.state == "SUCCEEDED" and complete.charged_credits == 1
    assert service.wallet("usuario").balance == 3
    assert service.wallet("usuario").reserved == 0
    assert service.process_generation(first.generation_id) == complete
    assert generator.calls == 1
    with sessions() as db:
        assert len(db.scalars(select(LedgerEntry)).all()) == 1


def test_falha_geracao_retorna_reserva(env):
    service, sessions, generator, _ = env
    generator.fail = True
    fund(sessions, amount=1)
    first = service.extra("usuario", uuid4(), ExtraGenerationRequest(theme=Theme.coragem))
    result = service.process_generation(first.generation_id)
    assert result.state == "FAILED" and result.charged_credits == 0
    assert service.wallet("usuario").balance == 1
    assert service.wallet("usuario").reserved == 0


def test_saldo_insuficiente_e_idempotencia_por_payload(env):
    service, sessions, _, _ = env
    with pytest.raises(HTTPException) as error:
        service.extra("u",uuid4(),ExtraGenerationRequest(theme=Theme.paz))
    assert error.value.status_code == 409
    assert error.value.detail["code"] == "INSUFFICIENT_CREDITS"
    fund(sessions, "novo", 1)
    key=uuid4()
    service.extra("novo",key,ExtraGenerationRequest(theme=Theme.paz))
    with pytest.raises(HTTPException) as error:
        service.extra("novo",key,ExtraGenerationRequest(theme=Theme.coragem))
    assert error.value.detail["code"] == "CONFLICT"


def test_compra_so_confirma_apos_verificacao_remota(env):
    service, sessions, _, payments = env
    key = uuid4()
    new = service.create_checkout("u",key,"creditos_15")
    assert new["price_cents"]==1100 and new["status"]=="PENDING"
    assert service.create_checkout("u",key,"creditos_15")==new
    assert payments.calls == 1
    assert service.wallet("u").balance == 0
    request = PurchaseVerifyRequest(provider="sumup",purchase_id=new["purchase_id"])
    assert service.verify("u",uuid4(),request).status=="PENDING"
    assert service.wallet("u").balance==0
    payments.status="PAID"
    assert service.verify("u",uuid4(),request).credits_granted==15
    assert service.verify("u",uuid4(),request).credits_granted==15
    assert service.wallet("u").balance==15
    with sessions() as db:
        assert len(db.scalars(select(LedgerEntry)).all())==1


def test_compra_nao_credita_usuario_diferente(env):
    service,_,_,payments=env
    order=service.create_checkout("u",uuid4(),"creditos_5")
    payments.status="PAID"
    with pytest.raises(HTTPException) as error:
        service.verify("outro",uuid4(),PurchaseVerifyRequest(provider="sumup",purchase_id=order["purchase_id"]))
    assert error.value.status_code==404
    assert service.wallet("outro").balance==0


def test_compra_divergente_nunca_credita(env):
    service,_,_,payments=env
    order=service.create_checkout("u",uuid4(),"creditos_30")
    payments.status="PAID"
    original = payments.retrieve
    payments.retrieve=lambda ident:dict(original(ident),amount=0.01)
    with pytest.raises(HTTPException) as exc:
        service.verify("u",uuid4(),PurchaseVerifyRequest(provider="sumup",purchase_id=order["purchase_id"]))
    assert exc.value.status_code==503
    assert service.wallet("u").balance==0


def test_historico_isolado_e_paginado(env):
    service,sessions,_,payments=env
    for _ in range(3):
        order=service.create_checkout("a",uuid4(),"creditos_5")
        payments.status="PAID"
        service.verify("a",uuid4(),PurchaseVerifyRequest(provider="sumup",purchase_id=order["purchase_id"]))
    first=service.transactions("a",None,2)
    assert len(first.items)==2 and first.next_cursor=="2"
    assert len(service.transactions("a",first.next_cursor,2).items)==1
    assert len(service.transactions("b",None,25).items)==0


def test_checkout_repetido_recupera_sem_criar_novo(env):
    service, sessions, _, gateway = env
    original_create = gateway.create
    falhar_depois_de_criar = True

    def perdeu_a_resposta(purchase_id, price_cents, product_id):
        original_create(purchase_id, price_cents, product_id)
        raise __import__('app.payments', fromlist=['PaymentUnavailable']).PaymentUnavailable('timeout simulado')

    def recuperar(purchase_id):
        for checkout_id, (ref, cents) in gateway.checkout_by_id.items():
            if ref == purchase_id:
                return {"id":checkout_id, "checkout_reference":ref,
                    "merchant_code":gateway.merchant_code, "currency":"BRL",
                    "amount":cents / 100,
                    "hosted_checkout_url":"https://checkout.sumup.com/pay/"+purchase_id}
        return None

    gateway.create = perdeu_a_resposta
    gateway.find_by_reference = recuperar
    key = uuid4()
    with pytest.raises(HTTPException) as e:
        service.create_checkout("usuario", key, "creditos_15")
    assert e.value.status_code == 503
    assert gateway.calls == 1
    recovered = service.create_checkout("usuario", key, "creditos_15")
    assert recovered["status"] == "PENDING" and recovered["price_cents"] == 1100
    assert gateway.calls == 1
    assert service.wallet("usuario").balance == 0


def test_checkout_repetido_sem_conciliacao_nao_duplica_cobranca(env):
    service, sessions, _, gateway = env
    def timeout(*args):
        gateway.calls += 1
        raise __import__('app.payments', fromlist=['PaymentUnavailable']).PaymentUnavailable('timeout')
    gateway.create = timeout
    gateway.find_by_reference = lambda _: None
    key = uuid4()
    with pytest.raises(HTTPException):
        service.create_checkout("usuario",key,"creditos_5")
    with pytest.raises(HTTPException):
        service.create_checkout("usuario",key,"creditos_5")
    assert gateway.calls == 1


@pytest.mark.parametrize("status", ["REFUNDED", "CHARGEBACK"])
def test_estorno_integral_recolhe_creditos_e_registra_deficit_uma_vez(env, status):
    service, sessions, _, payments = env
    purchase = service.create_checkout("u", uuid4(), "creditos_5")
    request = PurchaseVerifyRequest(provider="sumup", purchase_id=purchase["purchase_id"])
    payments.status = "PAID"
    assert service.verify("u", uuid4(), request).credits_granted == 5
    generation = ExtraGenerationRequest(theme=Theme.paz)
    spent = service.extra("u", uuid4(), generation)
    assert service.process_generation(spent.generation_id).state == "SUCCEEDED"
    reserved = service.extra("u", uuid4(), generation)

    payments.status = status
    for _ in range(2):
        result = service.verify("u", uuid4(), request)
        assert (result.status, result.credits_granted) == ("REJECTED", 0)
    payments.status = "PAID"
    assert service.verify("u", uuid4(), request).status == "REJECTED"
    wallet = service.wallet("u")
    assert (wallet.balance, wallet.reserved, wallet.available) == (1, 1, 0)
    assert service.process_generation(reserved.generation_id).state == "SUCCEEDED"
    with sessions() as db:
        assert db.get(Wallet, "u").reversal_debt == 2
        entries = db.scalars(select(LedgerEntry).where(LedgerEntry.reason == status)).all()
        assert [entry.delta for entry in entries] == [-5]

    next_purchase = service.create_checkout("u", uuid4(), "creditos_5")
    service.verify("u", uuid4(), PurchaseVerifyRequest(
        provider="sumup", purchase_id=next_purchase["purchase_id"]
    ))
    assert service.wallet("u").available == 3
    with sessions() as db:
        wallet = db.get(Wallet, "u")
        assert wallet.reversal_debt == 0
        assert sum(entry.delta for entry in db.scalars(select(LedgerEntry))) == wallet.balance


def test_estorno_antes_da_verificacao_impede_credito_tardio(env):
    service, sessions, _, payments = env
    purchase = service.create_checkout("u", uuid4(), "creditos_5")
    request = PurchaseVerifyRequest(provider="sumup", purchase_id=purchase["purchase_id"])
    payments.status = "CHARGEBACK"
    assert service.verify("u", uuid4(), request).status == "REJECTED"
    payments.status = "PAID"
    assert service.verify("u", uuid4(), request).status == "REJECTED"
    assert service.wallet("u").available == 0
    with sessions() as db:
        assert db.scalars(select(LedgerEntry)).all() == []


def test_confirmacoes_simultaneas_de_estorno_geram_um_lancamento(env):
    service, sessions, _, payments = env
    key = uuid4()
    purchase = service.create_checkout("u", key, "creditos_5")
    request = PurchaseVerifyRequest(provider="sumup", purchase_id=purchase["purchase_id"])
    payments.status = "PAID"
    assert service.verify("u", uuid4(), request).status == "VERIFIED"

    payments.status = "REFUNDED"
    retrieve = payments.retrieve
    ready = Barrier(2)

    def retrieve_simultaneously(checkout_id):
        ready.wait(timeout=5)
        return retrieve(checkout_id)

    payments.retrieve = retrieve_simultaneously
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = executor.map(lambda _: service.verify("u", uuid4(), request), range(2))
        assert [result.status for result in results] == ["REJECTED", "REJECTED"]

    replayed = service.create_checkout("u", key, "creditos_5")
    assert replayed["purchase_id"] == purchase["purchase_id"]
    assert replayed["checkout_url"] is None
    assert payments.calls == 1
    assert service.wallet("u").available == 0
    with sessions() as db:
        entries = db.scalars(select(LedgerEntry).where(LedgerEntry.reason == "REFUNDED")).all()
        assert [entry.delta for entry in entries] == [-5]
