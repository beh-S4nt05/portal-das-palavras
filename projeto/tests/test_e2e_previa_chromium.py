"""E2E VISUAL da prévia HTML v1.5; não substitui testes de APK Android.

A prévia não é enviada no pacote público. Para repetir o teste, defina
PORTAL_PREVIEW_HTML=/caminho/local/para/index.html.
"""
import os
from pathlib import Path
import shutil
import pytest
from playwright.sync_api import sync_playwright

ORIGEM_PADRAO=Path('/mnt/data/PORTAL_DAS_PALAVRAS_PRECO_CREDITOS_V15/preview/index.html')
PREVIEW=Path(os.environ.get('PORTAL_PREVIEW_HTML') or ORIGEM_PADRAO)

@pytest.fixture
def navegador_previa():
    if not PREVIEW.is_file():pytest.skip('Prévia privada não fornecida para testes de navegador')
    if not shutil.which('chromium'):pytest.skip('Chromium não está instalado')
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        ctx=browser.new_context(viewport={'width':393,'height':850},locale='pt-BR')
        page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(2000)
        page.set_content(PREVIEW.read_text(encoding='utf-8'),wait_until='domcontentloaded')
        try:yield page,errors
        finally:ctx.close();browser.close()


def test_previa_navega_pelas_seis_telas_sem_excecao_javascript(navegador_previa):
    page,errors=navegador_previa
    for route in ('home','bible','hymns','reader','favorites','notes'):
        # Esta navegação usa os mesmos manipuladores acionados pelos botões da demonstração.
        page.evaluate('(route) => go(route)',route)
        assert page.locator('body').inner_text()
    assert not errors,errors


def test_previa_sem_creditos_abre_modal_e_mostra_precos_corretos(navegador_previa):
    page,errors=navegador_previa
    page.get_by_role('button',name='Gerar reflexão extra · 1 crédito').click()
    close=page.get_by_role('button',name='Fechar janela de compra')
    assert close.is_visible()
    body=page.locator('body').inner_text()
    assert all(x in body for x in ('R$ 4,50','R$ 11,00','R$ 24,00','Adquirir créditos'))
    assert 'Nenhuma cobrança será realizada nesta prévia' in body
    close.click()
    assert not close.is_visible()
    assert not errors,errors


def test_previa_expande_cartoes_e_gera_sem_cobrar_renovacao_diaria(navegador_previa):
    page,errors=navegador_previa
    assert page.get_by_text('7 de 21 cartões bíblicos').count() == 1
    page.get_by_role('button',name='Gerar novos').click()
    assert page.get_by_text('14 de 21 cartões bíblicos').count() == 1
    page.get_by_role('button',name='Gerar novos').click()
    assert page.get_by_text('21 de 21 cartões bíblicos').count() == 1
    page.get_by_role('button',name='+3 créditos fictícios').click()
    assert '3 créditos' in page.locator('body').inner_text()
    page.get_by_role('button',name='Gerar reflexão extra · 1 crédito').click()
    assert '2 créditos' in page.locator('body').inner_text()
    page.get_by_role('button',name='Próximo dia').click()
    assert '2 créditos' in page.locator('body').inner_text()
    assert not errors,errors
