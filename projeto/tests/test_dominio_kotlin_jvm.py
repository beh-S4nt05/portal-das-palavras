"""Compila e executa testes reais Kotlin/JVM independentes de Android SDK."""
from pathlib import Path
import shutil
import subprocess
import pytest

ROOT=Path(__file__).resolve().parents[1]

def test_dominio_compila_e_executa_na_jvm(tmp_path):
    if not shutil.which('kotlinc') or not shutil.which('java'):
        pytest.skip('JDK ou compilador Kotlin não disponível')
    pkg=ROOT/'android/domain/src/main/kotlin/br/com/portaldaspalavras/domain'
    sources=[pkg / (x+'.kt') for x in ['Modelos','BibliaCatalogo','ConteudoEditorial']]
    target=tmp_path/'dominio-testes.jar'
    compile_=subprocess.run(['kotlinc', *map(str,sources),str(ROOT/'tests/TesteDominio.kt'),'-include-runtime','-d',str(target)],capture_output=True,text=True,timeout=55)
    assert compile_.returncode == 0,compile_.stderr
    result=subprocess.run(['java','-jar',str(target)],capture_output=True,text=True,timeout=15)
    assert result.returncode==0,result.stderr
    assert 'DOMINIO_KOTLIN_APROVADO: 24 verificações' in result.stdout, result.stdout
