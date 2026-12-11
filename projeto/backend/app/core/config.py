"""Configuração segura por ambiente; rejeita ativação incompleta de integrações.

Não cria credenciais, não efetua requisições e não faz deploy.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=None, extra="ignore", case_sensitive=False,
        str_strip_whitespace=True, hide_input_in_errors=True,
    )

    app_env: Literal["development", "test", "production"] = "development"
    database_url: SecretStr | None = None
    google_client_id: str | None = None
    sumup_merchant_code: str | None = None
    sumup_redirect_url: str | None = None
    product_timezone: str = "America/Manaus"
    provider_mode: Literal["disabled", "gemini"] = "disabled"
    gemini_api_key: SecretStr | None = Field(default=None, repr=False)
    # Modelo definido pelo operador a partir dos modelos efetivamente disponíveis na conta.
    # Não assumir nomes de modelos ou cotas futuras.
    gemini_model: str = ""
    billing_mode: Literal["disabled", "sumup_sandbox", "sumup_live"] = "disabled"
    sumup_access_token: SecretStr | None = Field(default=None, repr=False)
    sumup_webhook_secret: SecretStr | None = Field(default=None, repr=False)
    outbound_http_timeout_seconds: int = Field(default=20, ge=1, le=60)
    output_token_limit: int = Field(default=1200, ge=200, le=4096)

    @field_validator("product_timezone")
    @classmethod
    def valid_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("Fuso horário não reconhecido") from exc
        return value

    @model_validator(mode="after")
    def fail_closed(self) -> "Settings":
        if self.provider_mode == "gemini":
            if not self.gemini_api_key or not self.gemini_model:
                raise ValueError("A integração Gemini exige credencial e modelo configurados")
            if any(ch in self.gemini_model for ch in "/\\?#"):
                raise ValueError("Nome do modelo Gemini inválido")
        if self.billing_mode == "sumup_sandbox":
            if not self.sumup_access_token or not self.sumup_merchant_code:
                raise ValueError("A sandbox SumUp exige credencial e identificação do comerciante")
            if not self.sumup_access_token.get_secret_value().startswith("sup_sk_test_"):
                raise ValueError("Ambiente de teste exige credencial SumUp de teste")
        if self.billing_mode == "sumup_live":
            raise ValueError("Cobranças reais permanecerão bloqueadas até homologação")
        if self.app_env == "production":
            if not self.google_client_id:
                raise ValueError("Produção exige identidade Google configurada")
            if not self.database_url:
                raise ValueError("Produção exige banco de dados configurado")
            if self.billing_mode != "disabled":
                raise ValueError("Pagamentos ficam desativados durante esta fase")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cache por processo. Testes podem limpar via get_settings.cache_clear()."""
    return Settings()
