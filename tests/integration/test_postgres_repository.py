from __future__ import annotations

import os
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.risk import RiskConfig, RiskDecision, evaluate_risk
from nexus.domain.signals import TradingSignal, generate_signal
from nexus.infrastructure.persistence.database import verify_database
from nexus.infrastructure.persistence.models import (
    CandleRecord,
    MarketQuoteRecord,
    PaperTradeRecord,
    SignalRecord,
)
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

        paper_signal = TradingSignal(
            instrument="BTC-USDC-PERP",
            source="hyperliquid",
            direction="LONG",
            generated_at=now,
            based_on_candle_at=candles[-1].timestamp,
            observed_price=140.0,
            entry=140.0,
            stop=135.0,
            target_1=143.0,
            target_2=150.0,
            rationale=("integration test",),
            quality_score=80,
            expires_at=now + timedelta(minutes=5),
            invalidation="stop or trend reversal",
            actionability="REQUIRES_RISK_APPROVAL",
            market_regime="TRENDING_UP",
            support=130.0,
            resistance=150.0,
            range_position=0.5,
            volatility_pct=0.5,
            status="ACTIVE",
        )
        paper_risk = RiskDecision(True, "Approved", 2.0, 10.0)
        repository.create_paper_trade(paper_signal, paper_risk, "integration")
        repository.create_paper_trade(paper_signal, paper_risk, "integration")
        exit_candle = Candle(now + timedelta(minutes=1), 140.0, 144.0, 139.0, 143.5, 20.0)
        exit_snapshot = MarketSnapshot(
            "hyperliquid",
            "BTC-USDC-PERP",
            now + timedelta(minutes=2),
            143.5,
            (*candles, exit_candle),
            143.4,
            143.6,
            12.0,
            9.0,
        )
        repository.update_paper_trades(exit_snapshot)

        with sessions() as session:
            candle_count = session.scalar(select(func.count()).select_from(CandleRecord))
            quote_count = session.scalar(select(func.count()).select_from(MarketQuoteRecord))
            signal_count = session.scalar(select(func.count()).select_from(SignalRecord))
            paper_count = session.scalar(select(func.count()).select_from(PaperTradeRecord))
        assert candle_count == len(candles)
        assert quote_count == 1
        assert signal_count == 1
        assert paper_count == 1
        trades = repository.recent_paper_trades(10, "integration")
        assert len(trades) == 1
        assert trades[0]["account_id"] == "integration"
        assert trades[0]["status"] == "CLOSED"
        assert trades[0]["exit_reason"] == "TAKE_PROFIT_1"
        assert trades[0]["gross_pnl"] == 6.0
        assert repository.paper_performance("integration")["closed_trades"] == 1
        assert len(repository.recent_candles("BTC-USDC-PERP", "hyperliquid", 40)) == 40
        assert len(repository.recent_signals("BTC-USDC-PERP", 10)) == 1
        assert repository.get_risk_config("integration") == risk_config
        assert repository.get_setting("active_account_id", "missing") == "integration"
    finally:
        engine.dispose()
