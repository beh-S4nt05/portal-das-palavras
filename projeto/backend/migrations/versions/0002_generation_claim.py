"""Controle persistente de claim exclusivo da geração de reflexões.

Revision ID: 0002
Revises: 0001
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("generations", sa.Column("processing_started_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_generations_claim", "generations", ["state", "processing_started_at"], unique=False)


def downgrade():
    raise RuntimeError("Downgrade destrutivo bloqueado para preservar o histórico de gerações")
