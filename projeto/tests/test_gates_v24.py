"""Gates estáticos/reprodutíveis; complementam, não substituem os testes Android."""
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.main import app
from app.bible_metadata import VERSE_COUNTS


def test_openapi_executavel_e_arquivo_versionado_estao_sincronizados():
    arquivo = yaml.safe_load((ROOT / "contracts/openapi.yaml").read_text(encoding="utf-8"))
    assert arquivo == app.openapi()
    for uri in ("/v1/generations/extra", "/v1/purchases/checkout"):
        operation = arquivo["paths"][uri]["post"]
        assert operation["responses"]["429"]["content"]["application/json"]["schema"]["$ref"].endswith("ApiError")
        assert operation["responses"]["422"]["content"]["application/json"]["schema"]["$ref"].endswith("ApiError")


def test_android_contem_guardas_de_importacao_e_rascunho_local():
    code = (ROOT / "android/app/src/main/kotlin/br/com/portaldaspalavras/ui/estado/PortalViewModel.kt").read_text()
    assert "lerUtf8ComLimite(stream, 5_000_000)" in code
    assert "stream.readBytes()" not in code
    assert "mutexSalvamentoNotas.withLock" in code
    assert "portal-rascunhos-locais" in code
    assert "rascunhos.getString" in code
    hinos = (ROOT / "android/data/src/main/kotlin/br/com/portaldaspalavras/data/repository/AcervoLocal.kt").read_text()
    assert "dados.size <= 10_000_000" in hinos


def test_banco_versificacao_nao_contém_texto_biblico():
    arq = ROOT / "backend/app/bible_metadata.py"
    assert len(VERSE_COUNTS) == 66
    assert arq.stat().st_size < 5000
    assert "b64decode" in arq.read_text()
