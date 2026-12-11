"""Modelos Pydantic de REFERÊNCIA para o contrato OpenAPI v1.1.

Não é um backend de produção; não implementa segurança, pagamentos ou LLM.
"""
from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Theme(str, Enum):
    esperanca = "esperanca"
    gratidao = "gratidao"
    coragem = "coragem"
    paz = "paz"
    perseveranca = "perseveranca"


class BibleReference(StrictDTO):
    book_code: str = Field(min_length=2, max_length=10)
    chapter: int = Field(ge=1)
    verse: int = Field(ge=1)

    @model_validator(mode="after")
    def check_existing_reference(self):
        from .bible_metadata import valid_reference
        if not valid_reference(self.book_code, self.chapter, self.verse):
            raise ValueError("Referência bíblica inexistente na versificação de referência")
        return self


class Card(StrictDTO):
    id: str
    theme: Theme
    title_pt: str = Field(min_length=1)
    message_pt: str = Field(min_length=1)
    reflection_pt: str = Field(min_length=1)
    question_pt: str = Field(min_length=1)
    reference: BibleReference


class WalletResponse(StrictDTO):
    balance: int = Field(ge=0)
    reserved: int = Field(ge=0)
    available: int = Field(ge=0)
    synced_at: datetime

    @model_validator(mode="after")
    def validate_balance(self):
        if self.reserved > self.balance or self.available != self.balance - self.reserved:
            raise ValueError("Saldo disponível inconsistente")
        return self


class DailyInspiration(StrictDTO):
    date: date
    source: Literal["llm_free", "local_fallback"]
    card: Card
    cost_credits: Literal[0]
    reused: bool


class ExtraGenerationRequest(StrictDTO):
    theme: Theme
    reference: BibleReference | None = None


class ApiError(StrictDTO):
    code: Literal[
        "UNAUTHORIZED", "INSUFFICIENT_CREDITS", "INVALID_REFERENCE",
        "VALIDATION_FAILED", "RATE_LIMITED", "GENERATION_UNAVAILABLE",
        "PURCHASE_INVALID", "OPERATION_NOT_FOUND", "CONFLICT"
    ]
    message: str = Field(min_length=1)
    request_id: str


class GenerationStatus(StrictDTO):
    generation_id: UUID
    state: Literal["PENDING", "SUCCEEDED", "FAILED"]
    charged_credits: int = Field(ge=0, le=1)
    card: Card | None = None
    error: ApiError | None = None

    @model_validator(mode="after")
    def consistent_state(self):
        if self.state == "PENDING" and (self.charged_credits != 0 or self.card or self.error):
            raise ValueError("Operação pendente não pode possuir cartão ou débito")
        if self.state == "SUCCEEDED" and (self.charged_credits != 1 or self.card is None or self.error):
            raise ValueError("Sucesso precisa de cartão e cobrança unitária")
        if self.state == "FAILED" and (self.charged_credits != 0 or self.card is not None):
            raise ValueError("Falha não pode cobrar ou incluir cartão")
        return self


class PurchaseVerifyRequest(StrictDTO):
    provider: Literal["sumup"]
    purchase_id: UUID


class CheckoutRequest(StrictDTO):
    product_id: str = Field(min_length=1, max_length=40)


class CheckoutResponse(StrictDTO):
    purchase_id: UUID
    product_id: str
    status: Literal["CREATED", "PENDING", "VERIFIED"]
    checkout_url: str | None
    price_cents: int = Field(ge=0)
    currency: Literal["BRL"]


class PurchaseStatus(StrictDTO):
    status: Literal["PENDING", "VERIFIED", "REJECTED"]
    credits_granted: int = Field(ge=0)
    transaction_id: UUID | None = None
