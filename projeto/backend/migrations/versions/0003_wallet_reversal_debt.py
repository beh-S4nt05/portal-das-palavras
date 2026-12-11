"""Déficit de créditos após estorno integral de uma compra.

Revision ID: 0003
Revises: 0002
"""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "wallets",
        sa.Column(
            "reversal_debt", sa.Integer(),
            sa.CheckConstraint("reversal_debt >= 0", name="wallet_reversal_debt_nonnegative"),
            nullable=False, server_default=sa.text("0"),
        ),
    )


def downgrade():
    raise RuntimeError("Downgrade destrutivo bloqueado para preservar déficits de créditos")
