from __future__ import annotations

from sqlalchemy import Engine, create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker


def build_database(database_url: str) -> tuple[Engine, sessionmaker[Session]]:
    if not database_url.startswith("postgresql+psycopg://"):
        raise RuntimeError("NEXUS_DATABASE_URL must use postgresql+psycopg://")
    engine = create_engine(database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)
    return engine, sessionmaker(bind=engine, expire_on_commit=False)


def verify_database(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    inspector = inspect(engine)
    required = {
        "funding_events",
        "market_candles",
        "market_quotes",
        "risk_configs",
        "signals",
        "system_settings",
    }
    missing = required.difference(inspector.get_table_names())
    if missing:
        raise RuntimeError(
            f"Database migrations are incomplete; missing tables: {', '.join(sorted(missing))}"
        )
    funding_columns = {column["name"] for column in inspector.get_columns("funding_events")}
    required_funding_columns = {"funding_time", "funding_rate", "reference_price", "price_basis"}
    if not required_funding_columns.issubset(funding_columns):
        raise RuntimeError("Database migrations are missing required funding event columns")
    quote_columns = {column["name"] for column in inspector.get_columns("market_quotes")}
    if "book_received_at" not in quote_columns:
        raise RuntimeError("Database migrations are missing market_quotes.book_received_at")
