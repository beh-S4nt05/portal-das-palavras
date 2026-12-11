from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KOTLIN = ROOT / "android/app/src/main/kotlin/br/com/portaldaspalavras"


def test_tela_de_termos_existe_e_nao_justifica_copia_integral():
    tela = (KOTLIN / "ui/telas/TermosDireitosScreen.kt").read_text()
    assert 'fun TermosDireitosScreen(' in tela
    assert 'Leitura gratuita não significa reprodução livre' in tela
    assert 'tradução ou adaptação recente' in tela
    assert 'não cria isenção geral' in tela
    assert 'LEI_DIREITOS_AUTORAIS' in tela
    assert 'testTag("tela_termos_direitos")' in tela


def test_termos_sao_contextuais_sem_adicionar_nova_aba():
    rotas = (KOTLIN / "ui/TelasPortal.kt").read_text()
    assert 'TERMOS("Termos e direitos autorais")' in rotas
    assert 'Destino.TERMOS -> TermosDireitosScreen' in rotas
    lista = rotas.split('private val abas = ', 1)[1].split('\n', 1)[0]
    assert 'Destino.TERMOS' not in lista


def test_termos_acessiveis_em_menu_e_hinarios():
    header = (KOTLIN / "ui/componentes/CabecalhoPortal.kt").read_text()
    hinarios = (KOTLIN / "ui/telas/HinariosScreen.kt").read_text()
    assert 'Termos e direitos autorais' in header
    assert 'aoAbrirTermos()' in header
    assert 'Ler Termos e Direitos Autorais' in hinarios
    assert 'aoTermos' in hinarios


def test_documentacao_reconhece_limites_e_nao_declara_licenca_geral():
    matriz = (ROOT / "docs/MATRIZ_JURIDICA_HINARIOS_V21.md").read_text()
    for artigo in ['Art. 7º', 'Art. 29', 'Arts. 41–42', 'Art. 45', 'Art. 46']:
        assert artigo in matriz
    assert 'Não auditadas individualmente' in matriz
    assert 'NÃO incluir no APK/servidor público' in matriz
    assert 'grátis' not in matriz.lower().replace('aplicativo gratuito', '') or 'gratuito' in matriz


def test_teste_instrumentado_dos_termos_foi_escrito():
    test = (ROOT / 'android/app/src/androidTest/kotlin/br/com/portaldaspalavras/PortalFluxosInstrumentadosTest.kt').read_text()
    assert 'fun termosSaoAcessiveisPeloMenu' in test
