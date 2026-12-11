import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "android/data/src/main/assets"


def test_biblia_offline_tem_66_livros_e_versiculos():
    dados = json.loads((ASSETS / "biblia_licenciada.json").read_text(encoding="utf-8"))
    assert len(dados) == 66
    assert len(dados["GEN"]) == 50
    assert len(dados["PSA"]) == 150
    assert len(dados["REV"]) == 22
    assert dados["GEN"]["1"][0] == "No princípio, Deus criou os céus e a terra."
    assert sum(len(capitulo) for livro in dados.values() for capitulo in livro.values()) == 31_103
    vazios = {
        (livro, capitulo, indice + 1)
        for livro, capitulos in dados.items()
        for capitulo, versiculos in capitulos.items()
        for indice, texto in enumerate(versiculos)
        if not texto.strip()
    }
    assert vazios == {
        ("LUK", "17", 36), ("ACT", "8", 37), ("ACT", "15", 34),
        ("ACT", "24", 7), ("ROM", "16", 25),
    }


def test_biblia_registra_fonte_e_dominio_publico():
    info = (ASSETS / "BIBLIA_PORTUGUESA_MUNDIAL_INFO.txt").read_text(encoding="utf-8")
    assert "Bíblia Portuguesa Mundial" in info
    assert "domínio público" in info
    assert "ebible.org" in info
