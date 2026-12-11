"""Catálogo comercial de referência; preços do servidor em centavos inteiros.

Não concede créditos e não constitui integração ativa com a SumUp.
No checkout real, o servidor consulta e confirma preços/valores e situação da compra.
"""

from dataclasses import dataclass

PRECO_UNITARIO_REFERENCIA_CENTAVOS = 75

@dataclass(frozen=True)
class PacoteCredito:
    product_id: str
    credits: int
    currency: str
    price_cents: int

PACOTES = (
    PacoteCredito('creditos_5', 5, 'BRL', 450),
    PacoteCredito('creditos_15', 15, 'BRL', 1100),
    PacoteCredito('creditos_30', 30, 'BRL', 2400),
)

def obter_pacote(product_id: str) -> PacoteCredito | None:
    return next((p for p in PACOTES if p.product_id == product_id), None)
