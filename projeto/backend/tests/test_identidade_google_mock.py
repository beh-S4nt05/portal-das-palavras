"""Verificação de identidade com a biblioteca Google isolada por monkeypatch.

A assinatura NÃO é verificada externamente neste teste; nunca usar o mock em produção.
"""
import asyncio
import sys
from types import ModuleType
from types import SimpleNamespace
import pytest
from fastapi import HTTPException
from app.core.security import GoogleTokenVerifier, Identity, InvalidAuthentication, AuthenticationUnavailable
from app.core import config
from app import main


@pytest.fixture
def google_mock(monkeypatch):
    # Simula a interface da biblioteca Google, ausente no executor de testes.
    # Não simula uma assinatura válida: apenas testa o adaptador e suas validações.
    google = ModuleType('google'); google.__path__=[]
    auth = ModuleType('google.auth'); auth.__path__=[]
    transport = ModuleType('google.auth.transport'); transport.__path__=[]
    requests = ModuleType('google.auth.transport.requests'); requests.Request=lambda:object()
    oauth2 = ModuleType('google.oauth2'); oauth2.__path__=[]
    id_token = ModuleType('google.oauth2.id_token')
    id_token.verify_oauth2_token = lambda *args: {'iss':'accounts.google.com','sub':'teste'}
    google.auth=auth; google.oauth2=oauth2;auth.transport=transport
    transport.requests=requests;oauth2.id_token=id_token
    for module in (google,auth,transport,requests,oauth2,id_token):
        monkeypatch.setitem(sys.modules,module.__name__,module)
    return id_token


def test_google_verificador_exige_formato_id_token_antes_de_ir_a_rede():
    v=GoogleTokenVerifier('client-teste')
    for token in ('', 'nada', 'abc.def', 'a.b.c.d', 'x'*8193):
        with pytest.raises(InvalidAuthentication): v.verify_sync(token)


def test_google_verificacao_valida_audience_issuer_sujeito_via_biblioteca_mockada(monkeypatch, google_mock):
    from google.oauth2 import id_token
    seen=[]
    def verify(token, request, audience):
        seen.append((token,audience))
        return {'iss':'https://accounts.google.com','sub':'sujeito-validado'}
    monkeypatch.setattr(id_token,'verify_oauth2_token',verify)
    ident=GoogleTokenVerifier('oauth-client-portal').verify_sync('header.payload.signature')
    assert ident.subject=='google:sujeito-validado'
    assert seen==[('header.payload.signature','oauth-client-portal')]
    async_ident=asyncio.run(GoogleTokenVerifier('oauth-client-portal').verify('header.payload.signature'))
    assert async_ident==Identity(subject='google:sujeito-validado')


@pytest.mark.parametrize('response',[
    {'iss':'https://outro.com','sub':'usuario'},
    {'iss':'accounts.google.com','sub':''},
    {'iss':'accounts.google.com','sub':4},
    {'iss':'accounts.google.com','sub':'x'*161},
])
def test_google_verificacao_recusa_identidade_invalida(monkeypatch,response, google_mock):
    from google.oauth2 import id_token
    monkeypatch.setattr(id_token,'verify_oauth2_token',lambda *a,**k:response)
    with pytest.raises(InvalidAuthentication):
        GoogleTokenVerifier('client-teste').verify_sync('a.b.c')


def test_google_verificador_recusa_assinatura_invalida_sem_revelar_token(monkeypatch, google_mock):
    from google.oauth2 import id_token
    def invalid(*a,**k): raise ValueError('assinatura inválida')
    monkeypatch.setattr(id_token,'verify_oauth2_token',invalid)
    with pytest.raises(InvalidAuthentication) as exc:
        GoogleTokenVerifier('client-teste').verify_sync('segredo.payload.assinatura')
    assert 'segredo' not in str(exc.value)


def test_endpoint_autenticacao_nega_token_ausente_com_configuracao_completa(monkeypatch):
    fake_config=SimpleNamespace(google_client_id='client-teste',database_url='url-configurada')
    monkeypatch.setattr(config,'get_settings',lambda:fake_config)
    with pytest.raises(HTTPException) as exc:
        main.authenticate(None)
    assert exc.value.status_code==401


def test_endpoint_autenticacao_aceita_somente_identidade_validada_por_mock(monkeypatch):
    from app.core import security
    monkeypatch.setattr(config,'get_settings',lambda:SimpleNamespace(google_client_id='oauth-teste',database_url='url-configurada'))
    monkeypatch.setattr(security.GoogleTokenVerifier,'verify_sync',lambda self,token:Identity(subject='google:u'))
    assert main.authenticate('Bearer valido').identity_id=='google:u'


def test_configuracao_producao_exige_google_e_banco():
    with pytest.raises(Exception):
        config.Settings(app_env='production',google_client_id='client-ausente', database_url=None)
