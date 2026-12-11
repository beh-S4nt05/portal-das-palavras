import json
from pathlib import Path
from app.pricing import PACOTES, PRECO_UNITARIO_REFERENCIA_CENTAVOS, obter_pacote

def test_tabela_preco_fixos():
    assert PRECO_UNITARIO_REFERENCIA_CENTAVOS == 75
    assert [(p.credits, p.price_cents, p.currency) for p in PACOTES] == [(5,450,'BRL'),(15,1100,'BRL'),(30,2400,'BRL')]
    assert obter_pacote('creditos_15').price_cents == 1100
    assert obter_pacote('outro') is None

def test_tabela_mesma_do_json():
    path = Path(__file__).resolve().parents[1] / 'app' / 'credit_packages.json'
    data = json.loads(path.read_text(encoding='utf8'))
    assert [(p['credits'],p['price_cents']) for p in data['packages']] == [(p.credits,p.price_cents) for p in PACOTES]
