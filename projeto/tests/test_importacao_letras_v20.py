from pathlib import Path
import importlib.util
import json
import pytest

ROOT=Path(__file__).resolve().parents[1]
mod=ROOT/'ferramentas/validar_letras.py'
spec=importlib.util.spec_from_file_location('validador_letras',mod)
validador=importlib.util.module_from_spec(spec)
spec.loader.exec_module(validador)
IND=ROOT/'android/data/src/main/assets/indices_hinarios_referencia.json'
SAMPLES=ROOT/'dados_reservados/exemplos_letras_importacao_pessoal.json'


@pytest.mark.skipif(not IND.exists(), reason="Índice reservado não integra a transferência")
def test_indices_privados_validos():
    indices=json.loads(IND.read_text('utf8'))
    from collections import Counter
    assert len(indices)==1662
    assert Counter(x['hinario'] for x in indices)=={'HARPA':640,'CANTOR':581,'HCC':441}
    assert len({(x['hinario'],x['numero']) for x in indices})==1662


@pytest.mark.skipif(not SAMPLES.exists(), reason="Exemplos privados não distribuídos no pacote")
def test_letras_referencia_pessoal_importaveis():
    validos=validador.validar(SAMPLES,IND)
    assert {(x['hinario'],x['numero']) for x in validos} == {('HARPA',126),('CANTOR',30),('HCC',91)}
    assert all(len(x['letra'])>100 and '\n' in x['letra'] for x in validos)


@pytest.mark.skipif(not SAMPLES.exists(), reason="Exemplos privados não distribuídos no pacote")
def test_recusa_duplicatas(tmp_path):
    sample=json.loads(SAMPLES.read_text('utf8'))[0]
    arquivo=tmp_path/'duplicado.json'
    arquivo.write_text(json.dumps([sample,sample]))
    with pytest.raises(ValueError,match='duplicado'):
        validador.validar(arquivo,IND)


@pytest.mark.skipif(not SAMPLES.exists(), reason="Exemplos privados não distribuídos no pacote")
def test_recusa_hino_ausente(tmp_path):
    sample=json.loads(SAMPLES.read_text('utf8'))[0]
    sample['numero']=9999
    arquivo=tmp_path/'inexistente.json'
    arquivo.write_text(json.dumps([sample]))
    with pytest.raises(ValueError,match='ausente'):
        validador.validar(arquivo,IND)


@pytest.mark.skipif(not SAMPLES.exists(), reason="Exemplos privados não distribuídos no pacote")
def test_recusa_letra_vazia(tmp_path):
    sample=json.loads(SAMPLES.read_text('utf8'))[0]
    sample['letra']='  '
    arquivo=tmp_path/'vazio.json'
    arquivo.write_text(json.dumps([sample]))
    with pytest.raises(ValueError,match='vazia'):
        validador.validar(arquivo,IND)


def test_ui_importacao_e_leitura_longa():
    ui=(ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/telas/HinariosScreen.kt').read_text('utf8')
    reader=(ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/telas/LeituraScreen.kt').read_text('utf8')
    source=(ROOT/'android/data/src/main/kotlin/br/com/portaldaspalavras/data/repository/AcervoLocal.kt').read_text('utf8')
    nav=(ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/TelasPortal.kt').read_text('utf8')
    assert 'Catálogo pré-empacotado em XML' in ui
    assert 'Importar letras deste aparelho (JSON)' not in ui
    assert 'verticalScroll(rememberScrollState())' in reader
    assert 'letrasDisponiveis()[chave(hinario, numero)]' in source
    assert 'parseHinoXml' in source and 'xmlPath' in source
    assert 'ActivityResultContracts.OpenDocument()' not in nav


def test_nenhum_texto_completo_inserido_no_arquivo_publico():
    assets=ROOT/'android/data/src/main/assets'
    assert not (assets/'letras_hinos_aprovadas.json').exists()
    assert not (assets/'letras_hinos_aprovadas.json').exists()
