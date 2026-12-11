"""Casos de uso operacionais: controle diário, créditos, geração e pedidos.

Transações e idempotência no banco; execução externa fora do lock; contratos FastAPI.
Executar workers duráveis e migrations antes de colocar o backend em produção.
"""
from __future__ import annotations

import hashlib
import json
import threading
from urllib.parse import urlparse
from datetime import datetime, timedelta
from typing import Callable
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import select, update, func
from sqlalchemy.exc import IntegrityError

from .contracts import (ApiError, Card, DailyInspiration, ExtraGenerationRequest,
                        GenerationStatus, PurchaseStatus, PurchaseVerifyRequest,
                        WalletResponse)
from .editorial import daily_fallback
from .gemini import GenerationUnavailable, TextProvider, validate_card_ptbr
from .main import CreditPackage, CreditPackages, LedgerItem, LedgerPage
from .payments import PaymentGateway, PaymentUnavailable, amount_in_cents
from .pricing import PACOTES, obter_pacote
from .storage import DailyCard, Generation, LedgerEntry, Purchase, Wallet, now_utc


def api_error(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code, "message": message})


class PortalBusinessService:
    def __init__(self, session_factory, *, timezone: str = "America/Manaus",
                 generator: TextProvider | None = None, payment_gateway: PaymentGateway | None = None,
                 clock: Callable[[], datetime] = now_utc):
        self.sessions = session_factory
        self.timezone = ZoneInfo(timezone)
        self.generator = generator
        self.payments = payment_gateway
        self.clock = clock
        # Aplicável somente ao ambiente de testes SQLite em processo único.
        # PostgreSQL obtém lock através de SELECT FOR UPDATE.
        self._test_lock = threading.RLock()

    def _wallet(self, db, identity: str) -> Wallet:
        row = db.get(Wallet, identity, with_for_update=True)
        if row is None:
            row = Wallet(identity_id=identity, balance=0, reserved=0)
            db.add(row)
            db.flush()
        return row

    @staticmethod
    def _settle_reversal_debt(wallet: Wallet) -> None:
        recovered = min(wallet.reversal_debt, wallet.balance - wallet.reserved)
        wallet.balance -= recovered
        wallet.reversal_debt -= recovered

    def wallet(self, identity: str) -> WalletResponse:
        with self.sessions() as db, db.begin():
            row = self._wallet(db, identity)
            return WalletResponse(balance=row.balance, reserved=row.reserved,
                                  available=row.balance-row.reserved, synced_at=self.clock())

    def transactions(self, identity: str, cursor: str | None, limit: int) -> LedgerPage:
        if cursor and (not cursor.isdigit() or len(cursor) > 8):
            raise api_error(422, "VALIDATION_FAILED", "Cursor inválido.")
        offset = int(cursor or "0")
        with self.sessions() as db:
            stmt = select(LedgerEntry).where(LedgerEntry.identity_id == identity).order_by(
                LedgerEntry.created_at.desc(), LedgerEntry.id.desc()).offset(offset).limit(limit + 1)
            rows = db.scalars(stmt).all()
            return LedgerPage(items=[LedgerItem(id=UUID(x.id), delta=x.delta, reason=x.reason,
                    created_at=x.created_at.isoformat()) for x in rows[:limit]],
                    next_cursor=str(offset+limit) if len(rows) > limit else None)

    def daily(self, identity: str) -> DailyInspiration:
        day = self.clock().astimezone(self.timezone).date()
        with self._test_lock, self.sessions() as db, db.begin():
            # Lock a conta, serializando a criação do cartão por identidade.
            self._wallet(db, identity)
            saved = db.get(DailyCard, (identity, day))
            if saved:
                return DailyInspiration(date=day, source=saved.source,
                    card=Card.model_validate(saved.content), cost_credits=0, reused=True)
            card = daily_fallback(day)
            db.add(DailyCard(identity_id=identity, local_date=day, source="local_fallback",
                             content=card.model_dump(mode="json")))
            return DailyInspiration(date=day, source="local_fallback", card=card,
                                    cost_credits=0, reused=False)

    def extra(self, identity: str, key: UUID, payload: ExtraGenerationRequest) -> GenerationStatus:
        data = payload.model_dump(mode="json")
        canonical = json.dumps(data, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha256(canonical.encode()).hexdigest()
        with self._test_lock, self.sessions() as db, db.begin():
            wallet = self._wallet(db, identity)
            row = db.scalar(select(Generation).where(Generation.identity_id == identity,
                                                     Generation.idempotency_key == str(key)))
            if row:
                if row.request_hash != digest:
                    raise api_error(409, "CONFLICT", "Chave já utilizada com outros dados.")
                return self._generation_dto(row)
            if self.generator is None:
                raise api_error(503, "GENERATION_UNAVAILABLE", "Geração de novas reflexões indisponível.")
            # Rate limit por identidade persistido no banco: também funciona entre processos
            # quando a linha da carteira é travada em PostgreSQL.
            cutoff = self.clock() - timedelta(seconds=60)
            used = db.scalar(select(func.count()).select_from(Generation).where(
                Generation.identity_id == identity, Generation.created_at >= cutoff)) or 0
            if used >= 20:
                raise api_error(429, "RATE_LIMITED", "Limite de solicitações atingido. Tente mais tarde.")
            if wallet.balance-wallet.reserved < 1:
                raise api_error(409, "INSUFFICIENT_CREDITS", "Você não possui créditos suficientes.")
            wallet.reserved += 1
            row = Generation(id=str(uuid4()), identity_id=identity,
                             idempotency_key=str(key), request_hash=digest,
                             request_body=data, state="PENDING", created_at=self.clock())
            db.add(row)
            return self._generation_dto(row)

    def generation(self, identity: str, generation_id: UUID) -> GenerationStatus:
        with self.sessions() as db:
            row = db.get(Generation, str(generation_id))
            if row is None or row.identity_id != identity:
                raise api_error(404, "OPERATION_NOT_FOUND", "Geração não encontrada.")
            return self._generation_dto(row)

    @staticmethod
    def _generation_dto(row: Generation) -> GenerationStatus:
        error = (ApiError(code=row.error_code, message="Não foi possível gerar a reflexão.",
                          request_id=str(uuid4())) if row.error_code else None)
        return GenerationStatus(generation_id=UUID(row.id),
                   state="PENDING" if row.state == "PROCESSING" else row.state,
                   charged_credits=1 if row.state == "SUCCEEDED" else 0,
                   card=Card.model_validate(row.card) if row.card else None, error=error)

    def process_generation(self, generation_id: UUID) -> GenerationStatus:
        """Claim atômico no banco ANTES de chamar Gemini.

        Somente um worker pode mudar PENDING -> PROCESSING. Requisições repetidas
        retornam PENDING sem consultar o provedor e sem gastar tokens extras.
        """
        with self.sessions() as db, db.begin():
            claimed = db.execute(update(Generation).where(
                Generation.id == str(generation_id), Generation.state == "PENDING"
            ).values(state="PROCESSING", processing_started_at=now_utc()))
            row = db.get(Generation, str(generation_id))
            if row is None:
                raise api_error(404, "OPERATION_NOT_FOUND", "Geração não encontrada.")
            if claimed.rowcount != 1:
                return self._generation_dto(row)
            payload = ExtraGenerationRequest.model_validate(row.request_body)
            identity = row.identity_id

        card = None
        try:
            if self.generator is None:
                raise GenerationUnavailable("Gerador indisponível")
            card = self.generator.generate(payload.theme, payload.reference)
            validate_card_ptbr(card)
            if card.theme != payload.theme or (payload.reference and card.reference != payload.reference):
                raise GenerationUnavailable("Referência/tema incompatível")
        except Exception:
            # A falha do provedor ou de um adaptador mal configurado nunca pode
            # deixar a reserva retida; não registrar dados ou segredos do erro.
            card = None

        with self._test_lock, self.sessions() as db, db.begin():
            wallet = self._wallet(db, identity)
            row = db.get(Generation, str(generation_id), with_for_update=True)
            if row.state != "PROCESSING":
                return self._generation_dto(row)
            wallet.reserved -= 1
            row.processing_started_at = None
            if card is not None:
                wallet.balance -= 1
                row.state = "SUCCEEDED"
                row.card = card.model_dump(mode="json")
                db.add(LedgerEntry(id=str(uuid4()), identity_id=identity, delta=-1,
                                   reason="PAID_GENERATION", operation_key="gen:"+row.id))
            else:
                row.state = "FAILED"
                row.error_code = "GENERATION_UNAVAILABLE"
            self._settle_reversal_debt(wallet)
            return self._generation_dto(row)

    def fail_stalled_generations(self, *, timeout_seconds: int = 300, limit: int = 100) -> int:
        """Liberar reservas de jobs interrompidos SEM executar outra chamada ao Gemini.

        Deve ser executado por um supervisor. Um job em curso há tempo demais
        pode concluir posteriormente; o worker não debitará pois já estará FAILED.
        """
        if not 60 <= timeout_seconds <= 86400 or not 1 <= limit <= 1000:
            raise ValueError("Parâmetros de recuperação inválidos")
        cutoff = now_utc() - timedelta(seconds=timeout_seconds)
        with self.sessions() as db:
            ids = db.scalars(select(Generation.id).where(
                Generation.state == "PROCESSING",
                Generation.processing_started_at < cutoff
            ).order_by(Generation.processing_started_at).limit(limit)).all()
        recovered = 0
        for ident in ids:
            with self._test_lock, self.sessions() as db, db.begin():
                candidate = db.get(Generation, ident)
                if candidate is None:
                    continue
                wallet = self._wallet(db, candidate.identity_id)
                row = db.get(Generation, ident, with_for_update=True)
                # Revalida após lock e considera concorrência com worker terminado.
                started = row.processing_started_at
                if row.state != "PROCESSING" or started is None:
                    continue
                if started.replace(tzinfo=started.tzinfo or cutoff.tzinfo) >= cutoff:
                    continue
                row.state = "FAILED"
                row.error_code = "GENERATION_UNAVAILABLE"
                row.processing_started_at = None
                wallet.reserved -= 1
                self._settle_reversal_debt(wallet)
                recovered += 1
        return recovered

    def packages(self, identity: str) -> CreditPackages:
        return CreditPackages(items=[CreditPackage(product_id=x.product_id, credits=x.credits,
                    price_cents=x.price_cents, currency=x.currency) for x in PACOTES])

    @staticmethod
    def _check_checkout_response(checkout: dict, purchase: Purchase) -> tuple[str, str]:
        """Não confia em URL, recebedor, valor ou referência vindos do provedor."""
        checkout_id = checkout.get("id")
        checkout_url = checkout.get("hosted_checkout_url") or checkout.get("checkout_url")
        parsed = urlparse(checkout_url) if isinstance(checkout_url, str) else None
        if (not isinstance(checkout_id, str) or not checkout_id
            or not checkout.get("checkout_reference") == purchase.id
            or checkout.get("currency") != purchase.currency
            or amount_in_cents(checkout.get("amount")) != purchase.price_cents
            or not parsed or parsed.scheme != "https"
            or parsed.hostname != "checkout.sumup.com"
            or parsed.username or parsed.password or parsed.port is not None):
            raise PaymentUnavailable("Dados de checkout divergentes")
        return checkout_id, checkout_url

    def create_checkout(self, identity: str, key: UUID, product_id: str) -> dict:
        product = obter_pacote(product_id)
        if not product:
            raise api_error(422, "VALIDATION_FAILED", "Pacote de créditos desconhecido.")
        if self.payments is None:
            raise api_error(503, "GENERATION_UNAVAILABLE", "Compras ainda não estão disponíveis.")
        created = False
        with self._test_lock, self.sessions() as db, db.begin():
            self._wallet(db, identity)
            order = db.scalar(select(Purchase).where(Purchase.identity_id == identity,
                                                    Purchase.idempotency_key == str(key)))
            if order is not None:
                if order.product_id != product_id:
                    raise api_error(409, "CONFLICT", "Chave já utilizada com outro pacote.")
                if order.checkout_id:
                    return self._purchase_result(order)
            else:
                # Limite de criação de checkouts por identidade; idempotência não consome nova cota.
                cutoff = now_utc() - timedelta(minutes=1)
                recent = db.scalar(select(func.count()).select_from(Purchase).where(
                    Purchase.identity_id == identity, Purchase.created_at >= cutoff)) or 0
                if recent >= 10:
                    raise api_error(429, "RATE_LIMITED", "Muitas tentativas de compra. Aguarde um minuto.")
                order = Purchase(id=str(uuid4()), identity_id=identity, idempotency_key=str(key),
                                 product_id=product_id, credits=product.credits,
                                 price_cents=product.price_cents, currency=product.currency,
                                 status="CREATED")
                db.add(order)
                created = True
            order_id = order.id
        # Primeira tentativa: cria o checkout. Repetições: apenas consultam a SumUp
        # por referência, nunca enviam outro POST de status incerto.
        try:
            if created:
                checkout = self.payments.create(order_id, product.price_cents, product_id)
            else:
                recover = getattr(self.payments, "find_by_reference", None)
                if recover is None:
                    raise PaymentUnavailable("Conciliação não configurada")
                checkout = recover(order_id)
                if checkout is None:
                    raise PaymentUnavailable("Aguardando conciliação do pedido anterior")
            checkout_id, checkout_url = self._check_checkout_response(checkout, order)
            merchant = getattr(self.payments, "merchant_code", None)
            if merchant is not None and checkout.get("merchant_code") != merchant:
                raise PaymentUnavailable("Recebedor divergente")
        except (KeyError, PaymentUnavailable, ValueError) as exc:
            raise api_error(503, "GENERATION_UNAVAILABLE", "Não foi possível concluir o checkout; tente consultar novamente mais tarde.") from exc
        with self._test_lock, self.sessions() as db, db.begin():
            saved = db.get(Purchase, order_id, with_for_update=True)
            if saved.checkout_id is None:
                saved.checkout_id = checkout_id
                saved.checkout_url = checkout_url
                saved.status = "PENDING"
            elif saved.checkout_id != checkout_id:
                raise api_error(409, "CONFLICT", "Conciliação encontrou pagamentos divergentes.")
            return self._purchase_result(saved)

    @staticmethod
    def _purchase_result(p: Purchase) -> dict:
        # O contrato de checkout não inclui estados terminais de verificação.
        reversed_purchase = p.status == "REVERSED"
        return {"purchase_id": p.id, "product_id": p.product_id,
                "status": "PENDING" if reversed_purchase else p.status,
                "checkout_url": None if reversed_purchase else p.checkout_url,
                "price_cents": p.price_cents, "currency": p.currency}

    def verify(self, identity: str, key: UUID, payload: PurchaseVerifyRequest) -> PurchaseStatus:
        if payload.provider != "sumup":
            raise api_error(422, "PURCHASE_INVALID", "Provedor não permitido.")
        if self.payments is None:
            raise api_error(503, "GENERATION_UNAVAILABLE", "Verificação de compra indisponível.")
        with self.sessions() as db:
            purchase = db.get(Purchase, str(payload.purchase_id))
            if purchase is None or purchase.identity_id != identity:
                raise api_error(404, "OPERATION_NOT_FOUND", "Compra não encontrada.")
            if purchase.status == "REVERSED":
                return PurchaseStatus(status="REJECTED", credits_granted=0, transaction_id=None)
            if not purchase.checkout_id:
                return PurchaseStatus(status="PENDING", credits_granted=0, transaction_id=None)
            checkout_id = purchase.checkout_id
            expected_ref = purchase.id
            expected_cents = purchase.price_cents
        try:
            payment = self.payments.retrieve(checkout_id)
            if (not isinstance(payment, dict) or payment.get("id") != checkout_id or payment.get("checkout_reference") != expected_ref
                or payment.get("currency") != "BRL" or
                amount_in_cents(payment.get("amount")) != expected_cents):
                raise PaymentUnavailable("Comprovante divergente")
            merchant = getattr(self.payments, "merchant_code", None)
            if merchant is not None and payment.get("merchant_code") != merchant:
                raise PaymentUnavailable("Recebedor divergente")
        except PaymentUnavailable as exc:
            raise api_error(503, "GENERATION_UNAVAILABLE", "Compra não pôde ser verificada.") from exc
        status = payment.get("status")
        with self._test_lock, self.sessions() as db, db.begin():
            purchase = db.get(Purchase, expected_ref, with_for_update=True)
            if purchase is None or purchase.identity_id != identity:
                raise api_error(404, "OPERATION_NOT_FOUND", "Compra não encontrada.")
            if purchase.status == "REVERSED":
                return PurchaseStatus(status="REJECTED", credits_granted=0, transaction_id=None)
            if status in ("REFUNDED", "CHARGEBACK"):
                if purchase.status == "VERIFIED":
                    wallet = self._wallet(db, identity)
                    # Saldo menos déficit reflete o ledger e preserva reservas em andamento.
                    wallet.reversal_debt += purchase.credits
                    self._settle_reversal_debt(wallet)
                    db.add(LedgerEntry(id=str(uuid4()), identity_id=identity, delta=-purchase.credits,
                                       reason=status, operation_key="reversal:"+purchase.id))
                purchase.status = "REVERSED"
                return PurchaseStatus(status="REJECTED", credits_granted=0, transaction_id=None)
            if purchase.status == "VERIFIED":
                return PurchaseStatus(status="VERIFIED", credits_granted=purchase.credits,
                                      transaction_id=UUID(purchase.id))
            if status != "PAID":
                return PurchaseStatus(status="PENDING" if status == "PENDING" else "REJECTED",
                                      credits_granted=0, transaction_id=None)
            wallet = self._wallet(db, identity)
            wallet.balance += purchase.credits
            self._settle_reversal_debt(wallet)
            purchase.status = "VERIFIED"
            db.add(LedgerEntry(id=str(uuid4()), identity_id=identity, delta=purchase.credits,
                               reason="PURCHASE", operation_key="purchase:"+purchase.id))
            return PurchaseStatus(status="VERIFIED", credits_granted=purchase.credits,
                                  transaction_id=UUID(purchase.id))
