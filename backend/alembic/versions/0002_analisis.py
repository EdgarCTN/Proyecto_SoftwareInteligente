"""Tabla del historial de análisis."""
import sqlalchemy as sa

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analisis",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("modulo", sa.String(20), nullable=False),
        sa.Column("entrada", sa.JSON, nullable=False),
        sa.Column("resultado", sa.JSON, nullable=False),
        sa.Column("creado", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_analisis_modulo", "analisis", ["modulo"])


def downgrade() -> None:
    op.drop_table("analisis")
