"""Add causal order-book receipt timestamps to persisted quotes.

Revision ID: 0003_quote_book_receipt_time
Revises: 0002_paper_trading
Create Date: 2026-12-10
"""

import sqlalchemy as sa
from alembic import op

revision = "0003_quote_book_receipt_time"
down_revision = "0002_paper_trading"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "market_quotes",
        sa.Column("book_received_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("market_quotes", "book_received_at")
