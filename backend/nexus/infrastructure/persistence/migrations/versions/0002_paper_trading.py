"""Add auditable simulated paper trades.

Revision ID: 0002_paper_trading
Revises: 0001_initial_market_data
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from alembic import op

revision = "0002_paper_trading"
down_revision = "0001_initial_market_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "paper_trades",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("instrument", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=24), nullable=False),
        sa.Column("signal_id", sa.String(length=64), nullable=False, unique=True),
        sa.Column("account_id", sa.String(length=64), nullable=False),
        sa.Column("direction", sa.String(length=8), nullable=False),
        sa.Column("status", sa.String(length=12), nullable=False),
        sa.Column("entry_price", sa.Float(), nullable=False),
        sa.Column("stop_price", sa.Float(), nullable=False),
        sa.Column("target_price", sa.Float(), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("based_on_candle_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True)),
        sa.Column("exit_price", sa.Float()),
        sa.Column("exit_reason", sa.String(length=24)),
        sa.Column("gross_pnl", sa.Float()),
    )
    op.create_index("ix_paper_trades_status_opened", "paper_trades", ["status", "opened_at"])
    op.create_index(
        "ix_paper_trades_instrument_opened", "paper_trades", ["instrument", "opened_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_paper_trades_instrument_opened", table_name="paper_trades")
    op.drop_index("ix_paper_trades_status_opened", table_name="paper_trades")
    op.drop_table("paper_trades")
