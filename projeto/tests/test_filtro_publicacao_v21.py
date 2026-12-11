from ferramentas.filtrar_licencas_publicacao import filtrar
import pytest

BASE = {'hinario': 'HARPA', 'numero': 1, 'titulo': 'Hino de teste',
        'letra': 'Texto criado exclusivamente para teste, sem fonte externa.',
        'edicao_versao': 'versão de ensaio 1', 'evidencia_direitos': 'declaração interna de titularidade',
        'revisor': 'Revisor de testes', 'data_revisao': '2026-11-24',
        'status_direitos': 'titular_projeto', 'creditos': ['Composição de teste']}

def test_obra_propria_documentada_e_aceita():
    aprovados, pendentes = filtrar([BASE])
    assert len(aprovados) == 1 and not pendentes
    assert aprovados[0]['letra'] == BASE['letra']
    assert 'evidencia_direitos' not in aprovados[0]

@pytest.mark.parametrize('status', ['pendente','nao_publicar'])
def test_pendencias_nunca_sao_incluidas(status):
    aprovados, pendentes = filtrar([{**BASE, 'status_direitos': status}])
    assert not aprovados
    assert pendentes[0]['motivo'] == 'direitos_pendentes_ou_restritos'

@pytest.mark.parametrize('campo', ['edicao_versao','evidencia_direitos','revisor','data_revisao'])
def test_sem_evidencia_nao_se_publica(campo):
    aprovados, pendentes = filtrar([{**BASE, campo: ''}])
    assert not aprovados and pendentes[0]['motivo'] == 'sem_prova_ou_revisao_humana'

def test_dominio_publico_exige_autoria_e_traducao_verificada():
    aprovados, pendentes = filtrar([{**BASE, 'status_direitos': 'dominio_publico'}])
    assert not aprovados and pendentes[0]['motivo'] == 'faltam_autores_e_tradutores'
    ok = {**BASE, 'status_direitos': 'dominio_publico', 'autores_e_tradutores_verificados': True}
    assert len(filtrar([ok])[0]) == 1

def test_licenca_digital_exige_condicoes_especificadas():
    aprovados, pendentes = filtrar([{**BASE, 'status_direitos': 'licenca_digital'}])
    assert not aprovados and pendentes[0]['motivo'] == 'faltam_condicoes_da_licenca'
    assert len(filtrar([{**BASE, 'status_direitos': 'licenca_digital', 'termos_licenca': 'reprodução autorizada para aplicativo'}])[0]) == 1

def test_rejeita_duplicacao_e_identificador_invalido():
    with pytest.raises(ValueError):
        filtrar([BASE, BASE])
    with pytest.raises(ValueError):
        filtrar([{**BASE, 'numero': True}])
