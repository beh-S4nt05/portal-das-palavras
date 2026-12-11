"""Conteúdo original de fallback, sem reproduzir texto bíblico protegido."""
from __future__ import annotations
from datetime import date
from uuid import uuid4
from .contracts import Card, BibleReference, Theme

_EDITORIAL = (
    (Theme.esperanca, "Esperança que permanece", "Há momentos em que o caminho parece demorado.",
     "A perseverança pode nascer de passos pequenos e constantes.", "Qual é o próximo passo que você pode dar?", "PSA", 23, 1),
    (Theme.gratidao, "Reconhecer o bem", "A gratidão ajuda a perceber o que já foi recebido.",
     "Reserve um instante para recordar algo que merece reconhecimento.", "Pelo que você pode agradecer hoje?", "PSA", 100, 4),
    (Theme.coragem, "Avançar com confiança", "Coragem não significa ausência de receio.",
     "Pequenas decisões conscientes ajudam a atravessar momentos difíceis.", "O que você precisa enfrentar com serenidade?", "JOS", 1, 9),
    (Theme.paz, "Paz para este momento", "Nem todas as respostas surgem imediatamente.",
     "Procure cultivar silêncio e atenção ao que está ao seu alcance.", "Como encontrar um instante de descanso?", "PSA", 23, 2),
    (Theme.perseveranca, "Constância diária", "A jornada é construída um dia de cada vez.",
     "Uma pequena prática repetida pode fortalecer seu propósito.", "Qual hábito merece sua constância?", "GAL", 6, 9),
)


def daily_fallback(day: date) -> Card:
    row = _EDITORIAL[day.toordinal() % len(_EDITORIAL)]
    theme, title, message, reflection, question, book, chapter, verse = row
    return Card(id=f"diaria-{day.isoformat()}", theme=theme, title_pt=title,
                message_pt=message, reflection_pt=reflection, question_pt=question,
                reference=BibleReference(book_code=book, chapter=chapter, verse=verse))


def extra_fallback(theme: Theme) -> Card:
    """Utilizada apenas em testes; nunca comercializar substituição local silenciosamente."""
    row = next(x for x in _EDITORIAL if x[0] == theme)
    t, title, message, reflection, question, book, chapter, verse = row
    return Card(id=str(uuid4()), theme=t, title_pt=title, message_pt=message,
                reflection_pt=reflection, question_pt=question,
                reference=BibleReference(book_code=book, chapter=chapter, verse=verse))
