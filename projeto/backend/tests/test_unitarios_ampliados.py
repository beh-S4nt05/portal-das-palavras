"""Testes unitários novos, sem chamadas de rede nem provedor real."""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from app.contracts import (ApiError, BibleReference, Card, ExtraGenerationRequest,
                           GenerationStatus, Theme, WalletResponse)
from app.editorial import daily_fallback
from app.gemini import GenerationUnavailable, validate_card_ptbr
from app.payments import PaymentUnavailable, amount_in_cents
from app.pricing import PACOTES, obter_pacote


@pytest.mark.parametrize("cents,value", [(450, '4.50'),(1100,'11.00'),(2400,'24.00'),(75,Decimal('0.75'))])
def test_valor_monetario_exato_em_centavos(cents, value):
    assert amount_in_cents(value) == cents


@pytest.mark.parametrize("wrong", ["11.001",-1,"nan", "inf", "-0.01",object()])
def test_rejeitar_valores_ambiguos(wrong):
    with pytest.raises(PaymentUnavailable):
        amount_in_cents(wrong)


def test_pacotes_oficiais_nao_calculados_por_valor_base():
    assert [(p.product_id, p.credits, p.price_cents) for p in PACOTES] == [
        ("creditos_5",5,450),("creditos_15",15,1100),("creditos_30",30,2400)]
    assert obter_pacote("creditos_15").price_cents == 1100
    assert obter_pacote("creditos_999") is None


@pytest.mark.parametrize("field,value",[("balance",-1),("reserved",-1),("available",-1)])
def test_saldo_rejeita_valor_negativo(field, value):
    data={"balance":5, "reserved":1, "available":4, "synced_at":datetime.now(timezone.utc)}
    data[field]=value
    with pytest.raises(ValidationError): WalletResponse(**data)


@pytest.mark.parametrize("name", ["title_pt", "message_pt", "reflection_pt", "question_pt"])
def test_reflexao_nao_aceita_texto_vazio(name):
    data=daily_fallback(datetime.now(timezone.utc).date()).model_dump()
    data[name]=""
    with pytest.raises(ValidationError): Card(**data)


@pytest.mark.parametrize("text", ["The lord is my shepherd", "I cannot do that", "<script>alert('x')</script>"])
def test_filtro_recusa_idioma_ingles_ou_codigo_injetado(text):
    data=daily_fallback(datetime.now(timezone.utc).date()).model_dump()
    data["message_pt"]=text
    with pytest.raises(GenerationUnavailable): validate_card_ptbr(Card(**data))


def test_filtro_rejeita_pergunta_sem_interrogacao():
    data=daily_fallback(datetime.now(timezone.utc).date()).model_dump()
    data["question_pt"]="Como prosseguir hoje"
    with pytest.raises(GenerationUnavailable): validate_card_ptbr(Card(**data))


@pytest.mark.parametrize("payload",[{"theme":"paz","extra":"nao_permitido"},{"theme":"nao_existe"},{"theme":"paz","reference":{"book_code":"PSA","chapter":0,"verse":3}}])
def test_geracao_rejeita_campos_invalidos(payload):
    with pytest.raises(ValidationError): ExtraGenerationRequest.model_validate(payload)


def test_geracao_sucesso_exige_cartao_e_um_credito():
    with pytest.raises(ValidationError): GenerationStatus(generation_id=uuid4(),state="SUCCEEDED",charged_credits=0)
    with pytest.raises(ValidationError): GenerationStatus(generation_id=uuid4(),state="PENDING",charged_credits=1)


def test_validacao_referencia_biblica_exige_livro_capitulo_versiculo():
    with pytest.raises(ValidationError): BibleReference(book_code="",chapter=1,verse=1)
    with pytest.raises(ValidationError): BibleReference(book_code="PSA",chapter=1,verse=-1)


def test_mensagens_api_permitem_codigo_ptbr_sem_vazar_dados():
    error=ApiError(code="INSUFFICIENT_CREDITS",message="Você não possui créditos suficientes.",request_id=str(uuid4()))
    assert "créditos" in error.message
