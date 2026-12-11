"""Initial market candle and signal history tables.

Revision ID: 0001_initial_market_data
Revises:
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from alembic import op

revision = "0001_initial_market_data"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "market_candles",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("instrument", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=24), nullable=False),
        sa.Column("interval", sa.String(length=8), nullable=False),
        sa.Column("candle_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Float(), nullable=False),
        sa.Column("high", sa.Float(), nullable=False),
        sa.Column("low", sa.Float(), nullable=False),
        sa.Column("close", sa.Float(), nullable=False),
        sa.Column("volume", sa.Float(), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint(
            "instrument", "source", "interval", "candle_time", name="uq_market_candle_identity"
        ),
    )
    op.create_index(
        "ix_market_candles_instrument_source_time",
        "market_candles",
        ["instrument", "source", "candle_time"],
    )
    op.create_table(
        "signals",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("instrument", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=24), nullable=False),
        sa.Column("direction", sa.String(length=16), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("based_on_candle_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("observed_price", sa.Float(), nullable=False),
        sa.Column("entry", sa.Float()),
        sa.Column("stop", sa.Float()),
        sa.Column("target_1", sa.Float()),
        sa.Column("target_2", sa.Float()),
        sa.Column("rationale", sa.JSON(), nullable=False),
        sa.Column("quality_score", sa.Integer(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("invalidation", sa.String(length=500), nullable=False),
        sa.Column("actionability", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("market_regime", sa.String(length=24), nullable=False),
        sa.Column("support", sa.Float(), nullable=False),
        sa.Column("resistance", sa.Float(), nullable=False),
        sa.Column("range_position", sa.Float(), nullable=False),
        sa.Column("volatility_pct", sa.Float(), nullable=False),
        sa.Column("risk_approved", sa.Boolean(), nullable=False),
        sa.Column("risk_reason", sa.String(length=500), nullable=False),
        sa.Column("position_size", sa.Float()),
    )
    op.create_index("ix_signals_instrument_generated", "signals", ["instrument", "generated_at"])

    op.create_table(
        "market_quotes",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("instrument", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=24), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("mid_price", sa.Float(), nullable=False),
        sa.Column("best_bid", sa.Float(), nullable=False),
        sa.Column("best_ask", sa.Float(), nullable=False),
        sa.Column("bid_depth", sa.Float(), nullable=False),
        sa.Column("ask_depth", sa.Float(), nullable=False),
    )
    op.create_index(
        "ix_market_quotes_instrument_source_time",
        "market_quotes",
        ["instrument", "source", "received_at"],
    )

    op.create_table(
        "risk_configs",
        sa.Column("account_id", sa.String(length=64), primary_key=True),
        sa.Column("configured_capital", sa.Float(), nullable=False),
        sa.Column("risk_fraction", sa.Float(), nullable=False),
        sa.Column("max_notional_fraction", sa.Float(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "system_settings",
        sa.Column("key", sa.String(length=100), primary_key=True),
        sa.Column("value", sa.String(length=500), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("system_settings")
    op.drop_table("risk_configs")
    op.drop_index("ix_market_quotes_instrument_source_time", table_name="market_quotes")
    op.drop_table("market_quotes")
    op.drop_index("ix_signals_instrument_generated", table_name="signals")
    op.drop_table("signals")
    op.drop_index("ix_market_candles_instrument_source_time", table_name="market_candles")
    op.drop_table("market_candles")
