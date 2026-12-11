#!/usr/bin/env python3
"""Confirma que as falhas de referência, idioma e importação foram corrigidas."""
import sys
from pathlib import Path
from pydantic import ValidationError
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'projeto'/'backend'))
from app.contracts import BibleReference, Card, Theme
from app.gemini import validate_card_ptbr, GenerationUnavailable

try:
    BibleReference(book_code='ZZZ', chapter=99999, verse=99999)
    raise AssertionError('Referência inexistente aceita')
except ValidationError:
    pass
card = Card(id='teste', theme=Theme.paz,
            title_pt='Thinking about your journey',
            message_pt='Today we should explore new ways to build hope.',
            reflection_pt='We can discover a brighter future with every thoughtful step.',
            question_pt='What would you like to do differently today?',
            reference=BibleReference(book_code='PSA', chapter=23, verse=1))
try:
    validate_card_ptbr(card)
    raise AssertionError('Texto inglês aceito')
except GenerationUnavailable:
    pass
src=(ROOT/'projeto'/'android'/'app'/'src'/'main'/'kotlin'/'br'/'com'/'portaldaspalavras'/'ui'/'estado'/'PortalViewModel.kt').read_text()
assert 'lerUtf8ComLimite(stream, 5_000_000)' in src
assert 'stream.readBytes()' not in src
print('3 verificações de regressão: aprovadas')
