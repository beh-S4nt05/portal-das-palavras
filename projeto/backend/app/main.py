"""FastAPI integrada aos casos de uso e serviços financeiros em homologação.

Por segurança, autenticação e provedores externos ficam desligados por padrão.
A ativação em produção requer migrações, observabilidade e testes reais.
"""
from __future__ import annotations

from typing import Protocol
from functools import lru_cache
from uuid import UUID

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from uuid import uuid4
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .contracts import (
    ApiError, DailyInspiration, ExtraGenerationRequest, GenerationStatus,
    PurchaseStatus, PurchaseVerifyRequest, CheckoutRequest, CheckoutResponse, WalletResponse,
)


class Principal(BaseModel):
    identity_id: str


class LedgerItem(BaseModel):
    id: UUID
    delta: int
    reason: str
    created_at: str


class LedgerPage(BaseModel):
    items: list[LedgerItem]
    next_cursor: str | None


class CreditPackage(BaseModel):
    product_id: str
    credits: int = Field(ge=1)
    currency: str = Field(pattern="^BRL$")
    price_cents: int = Field(ge=0)


class CreditPackages(BaseModel):
    items: list[CreditPackage]


class PortalService(Protocol):
    def wallet(self, identity: str) -> WalletResponse: ...
    def transactions(self, identity: str, cursor: str | None, limit: int) -> LedgerPage: ...
    def daily(self, identity: str) -> DailyInspiration: ...
    def extra(self, identity: str, key: UUID, payload: ExtraGenerationRequest) -> GenerationStatus: ...
    def generation(self, identity: str, generation_id: UUID) -> GenerationStatus: ...
    def packages(self, identity: str) -> CreditPackages: ...
    def verify(self, identity: str, key: UUID, payload: PurchaseVerifyRequest) -> PurchaseStatus: ...
    def create_checkout(self, identity: str, key: UUID, product_id: str) -> dict: ...


def authenticate(authorization: str | None = Header(default=None, alias="Authorization")) -> Principal:
    """Autenticação real apenas por ID token Google verificado (audience e issuer)."""
    from .core.config import get_settings
    from .core.security import GoogleTokenVerifier, InvalidAuthentication, AuthenticationUnavailable
    settings = get_settings()
    if not settings.google_client_id or not settings.database_url:
        raise HTTPException(status_code=503, detail="Autenticação de produção não configurada")
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Autenticação obrigatória")
    try:
        identity = GoogleTokenVerifier(settings.google_client_id).verify_sync(authorization[7:])
    except InvalidAuthentication:
        raise HTTPException(status_code=401, detail="Identidade inválida")
    except AuthenticationUnavailable:
        raise HTTPException(status_code=503, detail="Autenticação indisponível")
    return Principal(identity_id=identity.subject)


@lru_cache(maxsize=1)
def _runtime_service():
    from .core.config import get_settings
    from .storage import make_session_factory
    from .domain_service import PortalBusinessService
    from .gemini import GeminiProvider
    from .payments import SumUpGateway
    settings = get_settings()
    if not settings.database_url or not settings.google_client_id:
        raise HTTPException(status_code=503, detail="Serviço não configurado")
    generator = GeminiProvider(settings.gemini_api_key.get_secret_value(),
        settings.gemini_model, timeout=settings.outbound_http_timeout_seconds,
        max_tokens=settings.output_token_limit) if settings.provider_mode == "gemini" else None
    gateway = (SumUpGateway(settings.sumup_access_token.get_secret_value(),
            settings.sumup_merchant_code, redirect_url=settings.sumup_redirect_url)
        if settings.billing_mode == "sumup_sandbox" else None)
    return PortalBusinessService(make_session_factory(settings.database_url.get_secret_value()),
        timezone=settings.product_timezone, generator=generator, payment_gateway=gateway)


def service() -> PortalService:
    return _runtime_service()


app = FastAPI(
    title="Portal das Palavras — contrato", version="2.4.0",
    responses={code: {"model": ApiError} for code in (401, 404, 409, 422, 429, 503)},
)


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):
    """Envelope estável previsto no OpenAPI; não expõe exceções de terceiros."""
    detail = exc.detail
    allowed_codes = set(ApiError.model_fields["code"].annotation.__args__)
    code_by_status = {
        401: "UNAUTHORIZED", 404: "OPERATION_NOT_FOUND", 409: "CONFLICT",
        422: "VALIDATION_FAILED", 429: "RATE_LIMITED",
        502: "GENERATION_UNAVAILABLE", 503: "GENERATION_UNAVAILABLE",
    }
    code = detail.get("code") if isinstance(detail, dict) else None
    if code not in allowed_codes:
        code = code_by_status.get(exc.status_code, "VALIDATION_FAILED")
    message = detail.get("message") if isinstance(detail, dict) else None
    if not message:
        message = "Não foi possível concluir a solicitação. Tente novamente."
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiError(code=code, message=message, request_id=str(uuid4())).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=ApiError(code="VALIDATION_FAILED", message="Dados da solicitação inválidos.", request_id=str(uuid4())).model_dump(),
    )



@app.get("/v1/wallet", response_model=WalletResponse)
def get_wallet(user: Principal = Depends(authenticate), svc: PortalService = Depends(service)):
    return svc.wallet(user.identity_id)


@app.get("/v1/wallet/transactions", response_model=LedgerPage)
def get_transactions(
    cursor: str | None = None,
    limit: int = 25,
    user: Principal = Depends(authenticate),
    svc: PortalService = Depends(service),
):
    if not 1 <= limit <= 100:
        raise HTTPException(422, detail="Limite de registros inválido")
    return svc.transactions(user.identity_id, cursor, limit)


@app.post("/v1/daily/refresh", response_model=DailyInspiration)
def post_daily(user: Principal = Depends(authenticate), svc: PortalService = Depends(service)):
    return svc.daily(user.identity_id)


@app.post("/v1/generations/extra", response_model=GenerationStatus,
          responses={202: {"model": GenerationStatus}, 409: {"model": ApiError}, 503: {"model": ApiError}})
def post_extra(
    payload: ExtraGenerationRequest,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    user: Principal = Depends(authenticate),
    svc: PortalService = Depends(service),
    background_tasks: BackgroundTasks = None,
):
    result = svc.extra(user.identity_id, idempotency_key, payload)
    if result.state == "PENDING" and background_tasks is not None and hasattr(svc, "process_generation"):
        background_tasks.add_task(svc.process_generation, result.generation_id)
    if result.state == "PENDING":
        return JSONResponse(status_code=status.HTTP_202_ACCEPTED, content=result.model_dump(mode="json"))
    return result


@app.get("/v1/generations/{generation_id}", response_model=GenerationStatus)
def get_generation(
    generation_id: UUID,
    user: Principal = Depends(authenticate),
    svc: PortalService = Depends(service),
):
    return svc.generation(user.identity_id, generation_id)


@app.get("/v1/purchases/packages", response_model=CreditPackages)
def get_packages(user: Principal = Depends(authenticate), svc: PortalService = Depends(service)):
    return svc.packages(user.identity_id)


@app.post("/v1/purchases/verify", response_model=PurchaseStatus,
          responses={202: {"model": PurchaseStatus}, 404: {"model": ApiError}, 503: {"model": ApiError}})
def post_purchase(
    payload: PurchaseVerifyRequest,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    user: Principal = Depends(authenticate),
    svc: PortalService = Depends(service),
):
    result = svc.verify(user.identity_id, idempotency_key, payload)
    if result.status == "PENDING":
        return JSONResponse(status_code=202, content=result.model_dump(mode="json"))
    return result


# IMPORTANTE: Esta app não deve ser implantada até autenticação, serviços reais,
# transações PostgreSQL, middleware de erro ApiError e observabilidade existirem.


@app.post("/v1/purchases/checkout", response_model=CheckoutResponse,
          responses={409: {"model": ApiError}, 503: {"model": ApiError}})
def post_checkout(
    payload: CheckoutRequest,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    user: Principal = Depends(authenticate),
    svc: PortalService = Depends(service),
):
    return svc.create_checkout(user.identity_id, idempotency_key, payload.product_id)
