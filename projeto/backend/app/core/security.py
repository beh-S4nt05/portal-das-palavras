"""Validação de identidade delegada a um verificador de tokens confiável.

Esta etapa não escolhe um provedor de identidade nem aceita tokens fictícios.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Identity:
    subject: str

    def __post_init__(self) -> None:
        if not self.subject or not self.subject.strip():
            raise ValueError("Identidade validada não pode ser vazia")


class InvalidAuthentication(Exception):
    """Erro de autenticação sem revelar o valor do token."""


class AuthenticationUnavailable(Exception):
    """Verificador de identidade não disponível."""


class TokenVerifier(Protocol):
    async def verify(self, token: str) -> Identity: ...


async def authenticate_bearer(
    authorization_header: str | None,
    verifier: TokenVerifier | None = None,
) -> Identity:
    """Negar acesso sem esquema Bearer válido e sem verificador configurado."""
    if not authorization_header:
        raise InvalidAuthentication("Autenticação obrigatória")
    scheme, sep, token = authorization_header.partition(" ")
    if not sep or scheme.lower() != "bearer" or not token or token != token.strip():
        raise InvalidAuthentication("Autorização inválida")
    if len(token) > 8192:
        raise InvalidAuthentication("Autorização inválida")
    if verifier is None:
        raise AuthenticationUnavailable("Autenticação não configurada")
    try:
        result = await verifier.verify(token)
    except InvalidAuthentication:
        raise
    except Exception as exc:
        # Não repassar exceções do provedor nem qualquer dado do token.
        raise AuthenticationUnavailable("Não foi possível validar o acesso") from exc
    if not isinstance(result, Identity):
        raise AuthenticationUnavailable("Resultado de identidade inválido")
    return result


class GoogleTokenVerifier:
    """Verifica Google ID token com assinatura, issuer, expiração e audience.

    Requer google-auth no servidor. Não aceita string de usuário fornecida pelo app.
    """
    def __init__(self, client_id: str):
        if not client_id:
            raise ValueError("Client ID obrigatório")
        self.client_id = client_id

    def verify_sync(self, token: str) -> Identity:
        if not token or len(token) > 8192 or token.count(".") != 2:
            raise InvalidAuthentication("Token inválido")
        try:
            from google.auth.transport import requests
            from google.oauth2 import id_token
        except ImportError as exc:
            raise AuthenticationUnavailable("Biblioteca de identidade não instalada") from exc
        try:
            info = id_token.verify_oauth2_token(token, requests.Request(), self.client_id)
        except ValueError as exc:
            raise InvalidAuthentication("Identidade inválida") from exc
        except Exception as exc:
            raise AuthenticationUnavailable("Identidade temporariamente indisponível") from exc
        if info.get("iss") not in {"accounts.google.com", "https://accounts.google.com"}:
            raise InvalidAuthentication("Provedor de identidade inválido")
        sub = info.get("sub")
        if not isinstance(sub, str) or not sub or len(sub) > 160:
            raise InvalidAuthentication("Sujeito inválido")
        return Identity(subject=f"google:{sub}")

    async def verify(self, token: str) -> Identity:
        from starlette.concurrency import run_in_threadpool
        return await run_in_threadpool(self.verify_sync, token)
