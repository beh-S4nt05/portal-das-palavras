"""Adaptador Gemini isolado: chaves apenas no servidor; sem preço ou dados pessoais."""
from __future__ import annotations
import json
import re
from typing import Protocol
import httpx
from .contracts import BibleReference, Card, Theme


class GenerationUnavailable(Exception):
    pass


class TextProvider(Protocol):
    def generate(self, theme: Theme, reference: BibleReference | None = None) -> Card: ...


class GeminiProvider:
    """Cliente REST de geração com saída JSON, limites de custo e timeout.

    O modelo deve ser escolhido por configuração após consultar quotas atuais.
    """
    def __init__(self, api_key: str, model: str, *, timeout: int = 20, max_tokens: int = 700,
                 client: httpx.Client | None = None):
        if not api_key or not model or any(c in model for c in "/\\?#"):
            raise ValueError("Configuração Gemini inválida")
        self._key = api_key
        self._model = model
        self._timeout = timeout
        self._max_tokens = max_tokens
        self._client = client

    def generate(self, theme: Theme, reference: BibleReference | None = None) -> Card:
        ref = (f"{reference.book_code} {reference.chapter}:{reference.verse}" if reference else "Escolha referência bíblica conhecida")
        instruction = (
            "Escreva UMA reflexão cristã original, exclusivamente em português brasileiro (pt-BR), "
            "tema: " + theme.value + "; referência: " + ref + ". "
            "Não cite o texto de nenhum versículo, não invente afirmações sobre traduções ou autores, "
            "não reproduza letras de hinos. Não faça aconselhamento médico. "
            "Retorne JSON com id, theme, title_pt, message_pt, reflection_pt, question_pt e "
            "reference {book_code,chapter,verse}. theme deve ser " + theme.value + ". "
            "Título, mensagem, reflexão e pergunta devem estar em português. "
            "Use somente uma referência correta e existente."
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self._model}:generateContent"
        payload = {"contents": [{"parts": [{"text": instruction}]}], "generationConfig": {
            "responseMimeType": "application/json", "maxOutputTokens": self._max_tokens,
            "temperature": 0.65,
        }}
        try:
            client = self._client or httpx.Client(timeout=self._timeout, follow_redirects=False)
            try:
                response = client.post(url, headers={"x-goog-api-key": self._key}, json=payload)
                response.raise_for_status()
                obj = response.json()
                text = obj["candidates"][0]["content"]["parts"][0]["text"]
                if len(text) > 10_000:
                    raise ValueError("Resposta excessiva")
                card = Card.model_validate(json.loads(text))
            finally:
                if self._client is None:
                    client.close()
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
            raise GenerationUnavailable("Serviço de geração temporariamente indisponível") from exc
        if card.theme != theme or (reference is not None and card.reference != reference):
            raise GenerationUnavailable("Resposta de geração inconsistente")
        validate_card_ptbr(card)
        return card


# Heurística conservadora local: evitar texto estrangeiro evidente sem gastar tokens.
# Não substitui identificação de idioma especializada, revisão humana ou curadoria.
_PT_MARKERS = frozenset("de do da dos das em no na nos nas para por com que uma um mais hoje seu sua nossa você vocês não neste nessa essa ser ter quando como ao até cada pelo pela também pode podemos Deus algo momento caminho vida confiança qual quais o os eu ela ele".split())
_EN_MARKERS = frozenset("the and of you your with will shall are is that this those have has hope faith today peace when because can should trust god lord heart strength love remember through what which while why how where not we our us be seek from gives give always there them his her only their another each every".split())


def _parece_ingles(texto: str) -> bool:
    termos = re.findall(r"[a-zA-ZÀ-ÿ]+", texto.casefold())
    if len(termos) < 4:
        return False
    en = sum(t in _EN_MARKERS for t in termos)
    pt = sum(t in _PT_MARKERS for t in termos)
    # Textos misturados e anglicismos pontuais não devem reprovar o cartão.
    # Textos longos sem qualquer indicação de português exigem revisão.
    return en >= 2 and en > pt or len(termos) >= 10 and pt == 0


def validate_card_ptbr(card: Card) -> None:
    """Filtro de formato, idioma provável e conteúdo não executável, sempre fail-closed.

    Aceitação automática só é feita para texto que passa pelos filtros locais;
    não se garante detecção linguística perfeita sem testes editoriais adicionais.
    """
    pieces = [card.title_pt, card.message_pt, card.reflection_pt, card.question_pt]
    if not all(4 <= len(x.strip()) <= 1600 for x in pieces):
        raise GenerationUnavailable("Resposta incompleta ou excessiva")
    haystack = " ".join(pieces).casefold()
    if any(phrase in haystack for phrase in (
        "as an ai", "i cannot", "the lord", "according to the bible",
        "javascript:", "<script", "<iframe", "data:text/html", "\u202e",
    )):
        raise GenerationUnavailable("Conteúdo não aprovado para publicação")
    if any(_parece_ingles(piece) for piece in pieces):
        raise GenerationUnavailable("A reflexão não está integralmente em português brasileiro")
    if not card.question_pt.strip().endswith("?"):
        raise GenerationUnavailable("Pergunta ausente")
