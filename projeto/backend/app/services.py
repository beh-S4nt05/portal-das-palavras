"""Fronteiras de serviço a serem implementadas sem expor segredos ao Android.

Esses protocolos mostram dependências; não criam compras, tokens ou saldo real.
"""
from typing import Protocol
from uuid import UUID
from .contracts import Card, DailyInspiration, ExtraGenerationRequest

class ProvedorLlm(Protocol):
    async def gerar_reflexao(self, tema: str, referencia: str | None) -> Card: ...

class ValidadorConteudo(Protocol):
    def validar_pt_br_e_referencia(self, card: Card) -> bool: ...

class RepositorioCreditos(Protocol):
    async def reservar_um(self, identidade: UUID, chave: UUID) -> bool: ...
    async def concluir_uma_geracao(self, identidade: UUID, chave: UUID, card: Card) -> None: ...
    async def cancelar_reserva(self, identidade: UUID, chave: UUID) -> None: ...

class VerificadorDeCompras(Protocol):
    async def verificar_com_loja(self, produto_id: str, token_de_compra: str): ...

# Serviço de produção não é criado neste template.
