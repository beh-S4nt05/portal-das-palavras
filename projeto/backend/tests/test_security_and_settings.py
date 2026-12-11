"""Testes da primeira fase: segurança e configuração por ambiente."""
from __future__ import annotations

import asyncio

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.security import (
    AuthenticationUnavailable,
    Identity,
    InvalidAuthentication,
    authenticate_bearer,
)


def test_configuracao_inicial_falha_fechada(monkeypatch):
    for name in (
        "APP_ENV", "DATABASE_URL", "PROVIDER_MODE", "GEMINI_API_KEY",
        "BILLING_MODE", "SUMUP_ACCESS_TOKEN", "SUMUP_WEBHOOK_SECRET",
    ):
        monkeypatch.delenv(name, raising=False)
    settings = Settings()
    assert settings.app_env == "development"
    assert settings.provider_mode == settings.billing_mode == "disabled"
    assert settings.gemini_api_key is None
    assert settings.sumup_access_token is None


@pytest.mark.parametrize("values", [
    {"provider_mode": "gemini"},
    {"provider_mode": "gemini", "gemini_api_key": "chave-ficticia", "gemini_model": ""},
    {"billing_mode": "sumup_sandbox"},
    {"billing_mode": "sumup_live", "sumup_access_token": "token"},
    {"app_env": "production"},
    {"app_env": "production", "database_url": "postgresql://local/portal", "billing_mode": "sumup_sandbox", "sumup_access_token": "token"},
    {"product_timezone": "Europa/Invalid"},
    {"output_token_limit": 999999},
])
def test_configuracao_insegura_bloqueada(values):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **values)


def test_gemini_em_ambiente_de_desenvolvimento_exige_chave_sem_exibi_la():
    key = "segredo-ficticio-que-nao-deve-ser-exibido"
    settings = Settings(_env_file=None, provider_mode="gemini", gemini_api_key=key,
                        gemini_model="modelo-de-teste")
    assert settings.gemini_api_key.get_secret_value() == key
    assert key not in repr(settings)


def test_recusa_credencial_ausente():
    with pytest.raises(InvalidAuthentication):
        asyncio.run(authenticate_bearer(None))


@pytest.mark.parametrize("header", ["Basic x", "Bearer ", "Bearer x ", "x", "Bearer " + "x" * 8193])
def test_recusa_formatos_invalidos(header):
    with pytest.raises(InvalidAuthentication):
        asyncio.run(authenticate_bearer(header))


def test_sem_verificador_nao_autoriza():
    with pytest.raises(AuthenticationUnavailable):
        asyncio.run(authenticate_bearer("Bearer token-ficticio"))


def test_verificador_autorizado_de_teste():
    class Verificador:
        async def verify(self, token: str) -> Identity:
            if token != "teste-valido":
                raise InvalidAuthentication("Acesso negado")
            return Identity(subject="identidade-exemplo")

    identity = asyncio.run(authenticate_bearer("Bearer teste-valido", Verificador()))
    assert identity.subject == "identidade-exemplo"
    with pytest.raises(InvalidAuthentication):
        asyncio.run(authenticate_bearer("Bearer errado", Verificador()))


def test_falha_de_integracao_nao_revela_token():
    class VerificadorQueFalha:
        async def verify(self, token: str) -> Identity:
            raise RuntimeError("falha do provedor")

    with pytest.raises(AuthenticationUnavailable) as exc:
        asyncio.run(authenticate_bearer("Bearer segredo-privado", VerificadorQueFalha()))
    assert "segredo-privado" not in str(exc.value)
