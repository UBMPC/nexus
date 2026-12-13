"""Persist venue-specific historical funding events.

Revision ID: 0004_historical_funding_events
Revises: 0003_quote_book_receipt_time
Create Date: 2026-12-13
"""

import sqlalchemy as sa
from alembic import op

revision = "0004_historical_funding_events"
down_revision = "0003_quote_book_receipt_time"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "funding_events",
        sa.Column("id", sa.String(length=64), primary_key=True),
        sa.Column("instrument", sa.String(length=64), nullable=False),
        sa.Column("source", sa.String(length=24), nullable=False),
        sa.Column("funding_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("funding_rate", sa.Float(), nullable=False),
        sa.Column("reference_price", sa.Float()),
        sa.Column("price_basis", sa.String(length=16)),
        sa.Column("rate_type", sa.String(length=24)),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("raw_payload", sa.JSON()),
        sa.UniqueConstraint(
            "instrument", "source", "funding_time", name="uq_funding_event_identity"
        ),
    )
    op.create_index(
        "ix_funding_events_instrument_source_time",
        "funding_events",
        ["instrument", "source", "funding_time"],
    )


def downgrade() -> None:
    op.drop_index("ix_funding_events_instrument_source_time", table_name="funding_events")
    op.drop_table("funding_events")
