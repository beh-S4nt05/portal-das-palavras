"""Checkout hospedado SumUp com confirmação servidor a servidor.

Nenhum estado de retorno do aplicativo ou callback concede saldo.
Não utilizar até habilitação comercial e verificação da política da loja.
"""
from __future__ import annotations
from decimal import Decimal, ROUND_HALF_UP
from typing import Protocol
from urllib.parse import quote
import httpx

class PaymentUnavailable(Exception):
    pass


class PaymentGateway(Protocol):
    def create(self, purchase_id: str, price_cents: int, product_id: str) -> dict: ...
    # REFUNDED e CHARGEBACK representam somente estornos integrais confirmados.
    def retrieve(self, checkout_id: str) -> dict: ...
    def find_by_reference(self, purchase_id: str) -> dict | None: ...


def amount_in_cents(value) -> int:
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount < 0:
            raise ValueError("Montante inválido")
        cents = amount * 100
        if cents != cents.to_integral_value(rounding=ROUND_HALF_UP):
            raise ValueError("Montante com mais de duas casas decimais")
        return int(cents)
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise PaymentUnavailable("Valor do pagamento inválido") from exc


class SumUpGateway:
    ENDPOINT = "https://api.sumup.com/v0.1/checkouts"

    def __init__(self, access_token: str, merchant_code: str, *, redirect_url: str | None = None,
                 client: httpx.Client | None = None):
        if not access_token or not merchant_code or len(merchant_code) > 40:
            raise ValueError("Credenciais SumUp incompletas")
        if redirect_url is not None and not redirect_url.startswith("https://"):
            raise ValueError("Redirecionamento precisa utilizar HTTPS")
        self._token = access_token
        self.merchant_code = merchant_code
        self.redirect_url = redirect_url
        self._client = client

    def _request(self, method: str, url: str, **kwargs):
        client = self._client or httpx.Client(timeout=15, follow_redirects=False)
        try:
            response = client.request(method, url, headers={"Authorization": f"Bearer {self._token}"}, **kwargs)
            response.raise_for_status()
            return response.json()
        except (ValueError, httpx.HTTPError) as exc:
            raise PaymentUnavailable("Provedor de pagamento indisponível") from exc
        finally:
            if self._client is None:
                client.close()

    def create(self, purchase_id: str, price_cents: int, product_id: str) -> dict:
        if not 1 <= price_cents <= 100_000 or len(purchase_id) > 64:
            raise PaymentUnavailable("Pedido inválido")
        data = {"checkout_reference": purchase_id, "amount": float(Decimal(price_cents) / 100),
                "currency": "BRL", "merchant_code": self.merchant_code,
                "description": f"Portal das Palavras — {product_id}",
                "hosted_checkout": {"enabled": True}}
        if self.redirect_url:
            data["redirect_url"] = self.redirect_url
        result = self._request("POST", self.ENDPOINT, json=data)
        if result.get("checkout_reference") != purchase_id or result.get("merchant_code") != self.merchant_code:
            raise PaymentUnavailable("Identificação de pedido inconsistente")
        if result.get("currency") != "BRL" or amount_in_cents(result.get("amount")) != price_cents:
            raise PaymentUnavailable("Valor do pedido inconsistente")
        return result

    def retrieve(self, checkout_id: str) -> dict:
        if not checkout_id or not all(c.isascii() and (c.isalnum() or c == '-') for c in checkout_id):
            raise PaymentUnavailable("Identificador de pagamento inválido")
        checkout = self._request("GET", f"{self.ENDPOINT}/{checkout_id}")
        if not isinstance(checkout, dict) or checkout.get("id") != checkout_id:
            raise PaymentUnavailable("Checkout divergente")
        if checkout.get("status") in ("PENDING", "FAILED", "EXPIRED"):
            return checkout
        if checkout.get("status") != "PAID":
            raise PaymentUnavailable("Estado de checkout desconhecido")
        return {**checkout, "status": self._settlement_status(checkout)}

    def _settlement_status(self, checkout: dict) -> str:
        transaction_id = checkout.get("transaction_id")
        if not isinstance(transaction_id, str) or not transaction_id:
            raise PaymentUnavailable("Checkout sem transação confirmada")
        merchant = quote(self.merchant_code, safe="")
        url = f"https://api.sumup.com/v2.1/merchants/{merchant}/transactions"
        transaction = self._request("GET", url, params={"id": transaction_id})
        cents = amount_in_cents(checkout.get("amount"))
        if (not isinstance(transaction, dict) or transaction.get("id") != transaction_id
                or transaction.get("merchant_code") != self.merchant_code
                or transaction.get("currency") != checkout.get("currency")
                or amount_in_cents(transaction.get("amount")) != cents):
            raise PaymentUnavailable("Transação divergente")

        events = transaction.get("transaction_events")
        if events is None:
            events = transaction.get("events", [])
        if not isinstance(events, list) or any(not isinstance(event, dict) for event in events):
            raise PaymentUnavailable("Eventos da transação inválidos")
        refunds = {}
        chargebacks = {}
        for event in events:
            kind, status = event.get("event_type", event.get("types")), event.get("status")
            if kind == "REFUND" and status in ("SUCCESSFUL", "REFUNDED"):
                amounts = refunds
            elif kind == "CHARGE_BACK" and status == "SUCCESSFUL":
                amounts = chargebacks
            else:
                continue
            event_id = event.get("id")
            amount = amount_in_cents(event.get("amount"))
            if type(event_id) is not int or amounts.get(event_id, amount) != amount:
                raise PaymentUnavailable("Evento de estorno divergente")
            amounts[event_id] = amount

        refunded, charged_back = sum(refunds.values()), sum(chargebacks.values())
        if max(refunded, charged_back) > cents:
            raise PaymentUnavailable("Valor de estorno divergente")
        if charged_back == cents and chargebacks:
            return "CHARGEBACK"
        if refunded == cents and refunds:
            return "REFUNDED"
        if (refunds or chargebacks or transaction.get("status") == "REFUNDED"
                or transaction.get("simple_status") in ("REFUNDED", "CHARGEBACK")):
            raise PaymentUnavailable("Estorno parcial ou sem valor integral confirmado")
        if transaction.get("status") != "SUCCESSFUL":
            raise PaymentUnavailable("Transação sem liquidação confirmada")
        return "PAID"

    def find_by_reference(self, purchase_id: str) -> dict | None:
        """Recupera uma operação cujo POST pode ter concluído antes de um timeout.

        Em caso de incerteza, o chamador não deve emitir outro POST: é melhor
        conciliar manualmente do que arriscar cobrança duplicada.
        """
        if not purchase_id or len(purchase_id) > 64 or not all(
            c.isascii() and (c.isalnum() or c == '-') for c in purchase_id
        ):
            raise PaymentUnavailable("Identificador de compra inválido")
        response = self._request("GET", self.ENDPOINT, params={"checkout_reference": purchase_id})
        if isinstance(response, list):
            candidates = response
        elif isinstance(response, dict):
            candidates = response.get("items", response.get("checkouts", []))
        else:
            raise PaymentUnavailable("Resposta de busca inválida")
        if not isinstance(candidates, list):
            raise PaymentUnavailable("Lista de pagamentos inválida")
        matched = [item for item in candidates if isinstance(item, dict)
                   and item.get("checkout_reference") == purchase_id]
        if len(matched) > 1:
            raise PaymentUnavailable("Mais de um pagamento com a mesma referência")
        return matched[0] if matched else None
