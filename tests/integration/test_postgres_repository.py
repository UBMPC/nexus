from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import generate_signal
from nexus.infrastructure.persistence.database import verify_database
from nexus.infrastructure.persistence.models import CandleRecord, MarketQuoteRecord, SignalRecord
from nexus.infrastructure.persistence.repository import MarketRepository

DATABASE_URL = os.getenv("NEXUS_DATABASE_URL")


@pytest.mark.skipif(DATABASE_URL is None, reason="PostgreSQL integration URL is not configured")
def test_postgres_migrations_and_repository_round_trip() -> None:
    assert DATABASE_URL is not None
    engine = create_engine(DATABASE_URL)
    try:
        verify_database(engine)
        sessions = sessionmaker(bind=engine, expire_on_commit=False)
        repository = MarketRepository(sessions)
        now = datetime.now(UTC)
        candles = tuple(
            Candle(
                now - timedelta(minutes=39 - index),
                100.0 + index,
                102.0 + index,
                99.0 + index,
                101.0 + index,
                10.0 + index,
            )
            for index in range(40)
        )
        snapshot = MarketSnapshot(
            "hyperliquid",
            "BTC-USDC-PERP",
            now,
            140.0,
            candles,
            139.9,
            140.1,
            12.0,
            9.0,
        )
        signal = generate_signal(snapshot, calculate_indicators(candles, snapshot.book_imbalance))
        risk_config = RiskConfig("integration", 10_000.0, 0.01, 0.2)
        risk = evaluate_risk(signal, risk_config)

        repository.save_snapshot(snapshot, signal, risk)
        repository.save_snapshot(snapshot, signal, risk)
        repository.save_quote(snapshot)
        repository.save_quote(snapshot)
        repository.save_risk_config(risk_config)
        repository.save_setting("active_account_id", "integration")

        with sessions() as session:
            candle_count = session.scalar(select(func.count()).select_from(CandleRecord))
            quote_count = session.scalar(select(func.count()).select_from(MarketQuoteRecord))
            signal_count = session.scalar(select(func.count()).select_from(SignalRecord))
        assert candle_count == len(candles)
        assert quote_count == 1
        assert signal_count == 1
        assert len(repository.recent_candles("BTC-USDC-PERP", "hyperliquid", 40)) == 40
        assert len(repository.recent_signals("BTC-USDC-PERP", 10)) == 1
        assert repository.get_risk_config("integration") == risk_config
        assert repository.get_setting("active_account_id", "missing") == "integration"
    finally:
        engine.dispose()
