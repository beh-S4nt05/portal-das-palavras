from pathlib import Path
try:
    import tomllib
except ImportError:
    import tomli as tomllib  # type: ignore[no-redef]  # Python 3.10 compat
ROOT=Path(__file__).resolve().parents[1]
def test_modulos_e_arquivos_chave():
    for path in [
        'android/settings.gradle.kts','android/app/build.gradle.kts',
        'android/domain/build.gradle.kts','android/data/build.gradle.kts',
        'android/app/src/main/AndroidManifest.xml',
        'backend/app/main.py','backend/app/contracts.py',
        'docs/DECISOES_VIGENTES.md','docs/PLANO_DE_FASES_E_PRS.md']:
        assert (ROOT/path).exists(),path

def test_android_telas_e_idioma():
    ui=(ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/TelasPortal.kt').read_text('utf-8')
    for tela in ['Início','Bíblia','Hinários','Leitura','Favoritos','Anotações']:
        assert tela in ui
    raiz=ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui'
    assert 'Adquirir créditos' in (raiz/'componentes/ModalCreditos.kt').read_text('utf-8')
    inicio=(raiz/'telas/InicioScreen.kt').read_text('utf-8')
    assert 'quantidade < 21' in inicio
    assert 'Gerar novos (+7 grátis)' in inicio
    assert 'Atualização diária gratuita' in inicio

def test_versoes_de_dependencias_centralizadas():
    cat=tomllib.loads((ROOT/'android/gradle/libs.versions.toml').read_text('utf-8'))
    assert 'agp' in cat['versions']
    assert 'composeBom' in cat['versions']
    assert 'room' in cat['versions']

def test_room_nao_apaga_historico_por_replace():
    dao=(ROOT/'android/data/src/main/kotlin/br/com/portaldaspalavras/data/local/NotasRoom.kt').read_text('utf-8')
    assert 'OnConflictStrategy.REPLACE' not in dao
    assert 'atualizarRevisaoAtual' in dao

def test_nao_existe_repositorio_git_nem_chaves():
    assert not (ROOT/'.git').exists()
    assert not list(ROOT.rglob('*.keystore'))
    assert not list(ROOT.rglob('*.jks'))


def test_seis_telas_isoladas_para_revisao():
    tela_dir=ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/telas'
    principais = {'InicioScreen','BibliaScreen','HinariosScreen','LeituraScreen',
                  'FavoritosScreen','AnotacoesScreen'}
    telas = {p.stem for p in tela_dir.glob('*.kt')}
    assert principais.issubset(telas)
    assert telas == principais | {'TermosDireitosScreen'}
    navegacao=(ROOT/'android/app/src/main/kotlin/br/com/portaldaspalavras/ui/TelasPortal.kt').read_text('utf-8')
    assert 'Destino.TERMOS' not in navegacao.split('private val abas = ',1)[1].split('\n',1)[0]
