from decimal import Decimal
import httpx
import pytest
from app.gemini import GeminiProvider, GenerationUnavailable
from app.payments import SumUpGateway, PaymentUnavailable, amount_in_cents
from app.contracts import Theme


def test_cents_nao_usa_arredondamento_bancario():
    assert amount_in_cents(11) == 1100
    assert amount_in_cents("4.50") == 450
    with pytest.raises(PaymentUnavailable): amount_in_cents("10.001")


def test_sumup_confere_checkout_e_nao_retorna_valor_divergente():
    def handler(request):
        assert request.url.host == "api.sumup.com"
        assert request.headers["authorization"] == "Bearer token-sandbox"
        if request.method == "POST":
            body = __import__('json').loads(request.content)
            return httpx.Response(201,json={**body, "id":"checkout-100",
                "hosted_checkout_url":"https://checkout.sumup.com/pay/checkout-100"})
        return httpx.Response(200,json={"id":"checkout-100", "status":"PENDING"})
    client = httpx.Client(transport=httpx.MockTransport(handler))
    gateway=SumUpGateway("token-sandbox", "M123", client=client)
    created = gateway.create("order-100", 450, "creditos_5")
    assert created["amount"]==4.5
    assert gateway.retrieve("checkout-100")["status"]=="PENDING"
    with pytest.raises(PaymentUnavailable): gateway.retrieve("../secrets")
    client.close()


def test_gemini_valida_tema_e_nao_expoe_chave_em_erros():
    def handler(request):
        assert request.url.host == "generativelanguage.googleapis.com"
        assert request.headers["x-goog-api-key"] == "credencial-exemplo"
        obj={"id":"c1","theme":"paz", "title_pt":"Um instante de paz",
            "message_pt":"Reserve um momento para refletir sobre o que importa.",
            "reflection_pt":"A serenidade ajuda a perceber novas possibilidades.",
            "question_pt":"Como cultivar mais tranquilidade hoje?",
            "reference":{"book_code":"PSA","chapter":23,"verse":2}}
        return httpx.Response(200,json={"candidates":[{"content":{"parts":[{"text":__import__('json').dumps(obj)}]}}]})
    client=httpx.Client(transport=httpx.MockTransport(handler))
    gateway=GeminiProvider("credencial-exemplo","gemini-3-flash",client=client)
    card=gateway.generate(Theme.paz)
    assert card.theme==Theme.paz
    with pytest.raises(GenerationUnavailable) as err:
        gateway.generate(Theme.coragem)
    assert "credencial-exemplo" not in str(err.value)
    client.close()


def test_sumup_recupera_checkout_por_referencia():
    def handler(request):
        assert request.method == 'GET'
        assert request.url.params['checkout_reference'] == 'pedido-100'
        return httpx.Response(200, json=[{"checkout_reference":"pedido-100", "id":"checkout-100"}])
    client = httpx.Client(transport=httpx.MockTransport(handler))
    gateway = SumUpGateway('token-sandbox', 'M123', client=client)
    assert gateway.find_by_reference('pedido-100')['id'] == 'checkout-100'
    with pytest.raises(PaymentUnavailable):
        gateway.find_by_reference('../perigoso')
    client.close()


@pytest.mark.parametrize(("kind", "status", "amount", "expected"), [
    ("REFUND", "REFUNDED", 4.50, "REFUNDED"),
    ("CHARGE_BACK", "SUCCESSFUL", 4.50, "CHARGEBACK"),
    ("REFUND", "PENDING", 4.50, "PAID"),
    ("REFUND", "REFUNDED", 2.25, None),
])
def test_sumup_verifica_estorno_na_transacao(kind, status, amount, expected):
    payment = {"merchant_code": "M123", "currency": "BRL", "amount": 4.50}
    event = {"id": 1, "event_type": kind, "status": status, "amount": amount}

    def handler(request):
        assert request.method == "GET"
        if request.url.path == "/v0.1/checkouts/checkout-100":
            return httpx.Response(200, json={
                **payment, "id": "checkout-100", "checkout_reference": "order-100",
                "transaction_id": "tx-100", "status": "PAID",
            })
        assert request.url.path == "/v2.1/merchants/M123/transactions"
        assert request.url.params["id"] == "tx-100"
        return httpx.Response(200, json={
            **payment, "id": "tx-100", "status": "SUCCESSFUL",
            "transaction_events": [event, event],
        })

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        gateway = SumUpGateway("token-sandbox", "M123", client=client)
        if expected is None:
            with pytest.raises(PaymentUnavailable, match="Estorno parcial"):
                gateway.retrieve("checkout-100")
        else:
            assert gateway.retrieve("checkout-100")["status"] == expected
