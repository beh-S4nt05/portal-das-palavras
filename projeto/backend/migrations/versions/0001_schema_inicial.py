"""Esquema financeiro inicial congelado na revisão 0001 (sem importar ORM mutável).

Revision ID: 0001
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "wallets",
        sa.Column("identity_id", sa.String(160), primary_key=True),
        sa.Column("balance", sa.Integer(), nullable=False),
        sa.Column("reserved", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("balance >= 0 AND reserved >= 0 AND balance >= reserved", name="wallet_nonnegative"),
    )
    op.create_table(
        "credit_ledger",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("identity_id", sa.String(160), sa.ForeignKey("wallets.identity_id"), nullable=False),
        sa.Column("delta", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(48), nullable=False),
        sa.Column("operation_key", sa.String(100), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_credit_ledger_identity_id", "credit_ledger", ["identity_id"])
    op.create_table(
        "daily_cards",
        sa.Column("identity_id", sa.String(160), primary_key=True),
        sa.Column("local_date", sa.Date(), primary_key=True),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("source", sa.String(24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True)),
    )
    op.create_table(
        "generations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("identity_id", sa.String(160), nullable=False),
        sa.Column("idempotency_key", sa.String(36), nullable=False),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("request_body", sa.JSON(), nullable=False),
        sa.Column("state", sa.String(16), nullable=False),
        sa.Column("card", sa.JSON(), nullable=True),
        sa.Column("error_code", sa.String(36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("identity_id", "idempotency_key", name="generation_idempotency"),
    )
    op.create_index("ix_generations_identity_id", "generations", ["identity_id"])
    op.create_table(
        "purchases",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("identity_id", sa.String(160), nullable=False),
        sa.Column("idempotency_key", sa.String(36), nullable=False),
        sa.Column("product_id", sa.String(40), nullable=False),
        sa.Column("credits", sa.Integer(), nullable=False),
        sa.Column("price_cents", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("checkout_id", sa.String(100), unique=True, nullable=True),
        sa.Column("checkout_url", sa.String(600), nullable=True),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("identity_id", "idempotency_key", name="purchase_idempotency"),
    )
    op.create_index("ix_purchases_identity_id", "purchases", ["identity_id"])


def downgrade():
    raise RuntimeError("Migração destrutiva bloqueada para preservar créditos e compras")
