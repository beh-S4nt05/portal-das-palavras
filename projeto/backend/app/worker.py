"""Reprocessamento controlado de tarefas reservadas após reinício.

Executar via supervisor externo, em processo único por fila nesta fase.
Em produção distribuir via fila durável com lease e limitação de concorrência.
"""
from __future__ import annotations
from uuid import UUID
from sqlalchemy import select
from .domain_service import PortalBusinessService
from .storage import Generation


def process_pending(service: PortalBusinessService, limit: int = 20) -> int:
    with service.sessions() as db:
        ids = db.scalars(select(Generation.id).where(Generation.state == "PENDING")
                         .order_by(Generation.created_at).limit(limit)).all()
    service.fail_stalled_generations()
    for identifier in ids:
        service.process_generation(UUID(identifier))
    return len(ids)


def run_worker(*, once: bool = False, interval_seconds: int = 5, batch_size: int = 20):
    """Runner CLI seguro para uma fila persistida em PostgreSQL.

    O serviço só processa operações registradas em banco; o claim atômico
    impede executar uma mesma operação duas vezes. Não grava segredos em logs.
    """
    import time
    from .core.config import get_settings
    from .storage import make_session_factory
    from .gemini import GeminiProvider
    from .domain_service import PortalBusinessService

    if not 1 <= interval_seconds <= 60 or not 1 <= batch_size <= 100:
        raise ValueError("Intervalo ou lote inválido")
    cfg = get_settings()
    if not cfg.database_url or cfg.provider_mode != "gemini" or not cfg.gemini_api_key:
        raise RuntimeError("Worker desativado: banco e provedor Gemini não configurados")
    sessions = make_session_factory(cfg.database_url.get_secret_value())
    provider = GeminiProvider(cfg.gemini_api_key.get_secret_value(), cfg.gemini_model,
                              timeout=cfg.outbound_http_timeout_seconds, max_tokens=cfg.output_token_limit)
    svc = PortalBusinessService(sessions, timezone=cfg.product_timezone, generator=provider)
    while True:
        process_pending(svc, limit=batch_size)
        if once:
            return
        time.sleep(interval_seconds)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Worker de reflexões do Portal das Palavras")
    parser.add_argument("--once", action="store_true", help="Executar somente um lote")
    parser.add_argument("--interval", type=int, default=5, help="Intervalo em segundos")
    parser.add_argument("--batch-size", type=int, default=20, help="Operações por rodada")
    params = parser.parse_args()
    run_worker(once=params.once, interval_seconds=params.interval, batch_size=params.batch_size)
