import json
from pathlib import Path
from collections import Counter
import pytest

ROOT = Path(__file__).resolve().parents[1]
CATALOGO = ROOT/'dados_reservados/indices_hinarios_pendentes.json'
if not CATALOGO.exists():
    CATALOGO = ROOT/'data/catalogos/indices_hinarios.json'
if not CATALOGO.exists():
    pytest.skip('Catálogo reservado excluído deste pacote; teste requer importação licenciada', allow_module_level=True)
DATA = json.loads(CATALOGO.read_text('utf-8'))

def test_todos_indices_presentes_sem_letras_nao_liberadas():
    contagem = Counter(item['hinario'] for item in DATA)
    assert contagem == {'HARPA': 640, 'CANTOR': 581, 'HCC': 441}
    assert len(DATA) == 1662
    assert all(item['situacao_letra'] == 'pendente_validacao' for item in DATA)
    assert all('lyrics' not in item and 'letra' not in item for item in DATA)

def test_numeros_unicos_e_limites_corretos():
    for nome, ultimo, total in [('HARPA',640,640),('CANTOR',581,581),('HCC',613,441)]:
        registros = [i for i in DATA if i['hinario'] == nome]
        numeros = [i['numero'] for i in registros]
        assert len(numeros) == len(set(numeros)) == total
        assert min(numeros) == 1 and max(numeros) == ultimo
        assert all(i['titulo'].strip() for i in registros)

def test_hcc_preserva_lacunas_de_leituras_biblicas():
    numeros = {i['numero'] for i in DATA if i['hinario'] == 'HCC'}
    assert len(set(range(1,614)) - numeros) == 172
