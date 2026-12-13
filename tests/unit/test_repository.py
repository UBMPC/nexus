from dataclasses import replace
from datetime import UTC, datetime, timedelta

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

import pytest

from nexus.domain.funding import FundingEvent
from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import generate_signal
from nexus.infrastructure.persistence.models import (
    Base,
    CandleRecord,
    FundingEventRecord,
    MarketQuoteRecord,
    SignalRecord,
)
from nexus.infrastructure.persistence.repository import MarketRepository


def make_snapshot() -> MarketSnapshot:
    now = datetime.now(UTC)
    candles = tuple(
        Candle(
            now - timedelta(minutes=39 - index),
            100 + index,
            102 + index,
            99 + index,
            101 + index,
            10 + index,
        )
        for index in range(40)
    )
    return MarketSnapshot(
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


def test_repository_persists_idempotent_candles_and_signal() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    repository = MarketRepository(sessions)
    snapshot = make_snapshot()
    observed_at = snapshot.received_at - timedelta(seconds=2)
    snapshot = replace(snapshot, book_received_at=observed_at)
    signal = generate_signal(snapshot, calculate_indicators(snapshot.candles))
    risk = evaluate_risk(signal, RiskConfig())

    repository.save_snapshot(snapshot, signal, risk)
    repository.save_snapshot(snapshot, signal, risk)
    repository.save_quote(snapshot)
    repository.save_quote(snapshot)

    with sessions() as session:
        candle_count = session.scalar(select(func.count()).select_from(CandleRecord))
        signal_count = session.scalar(select(func.count()).select_from(SignalRecord))
        quote_count = session.scalar(select(func.count()).select_from(MarketQuoteRecord))
    assert candle_count == len(snapshot.candles)
    assert signal_count == 1
    assert quote_count == 1
    assert len(repository.recent_candles("BTC-USDC-PERP", "hyperliquid", 40)) == 40
    assert len(repository.recent_signals("BTC-USDC-PERP", 10)) == 1

    start_at = snapshot.candles[0].timestamp
    end_at = snapshot.received_at + timedelta(minutes=1)
    candles, order_books = repository.historical_replay_data("hyperliquid", start_at, end_at)
    assert len(candles) == len(snapshot.candles)
    assert len(order_books) == 1
    assert order_books[0].source == "hyperliquid"
    assert order_books[0].timestamp == observed_at
    assert repository.historical_replay_data("binance", start_at, end_at) == ((), ())

    execution_quotes = repository.historical_execution_quotes(
        "hyperliquid", observed_at - timedelta(seconds=1), observed_at + timedelta(seconds=1)
    )
    assert len(execution_quotes) == 1
    assert execution_quotes[0].observed_at == observed_at
    assert execution_quotes[0].best_bid == snapshot.best_bid
    assert execution_quotes[0].best_ask == snapshot.best_ask
    assert execution_quotes[0].bid_depth == snapshot.bid_depth
    assert execution_quotes[0].ask_depth == snapshot.ask_depth
    assert repository.historical_execution_quotes(
        "binance", observed_at - timedelta(seconds=1), observed_at + timedelta(seconds=1)
    ) == ()

    legacy_quote = replace(snapshot, book_received_at=None)
    repository.save_quote(legacy_quote)
    _, verified_books = repository.historical_replay_data("hyperliquid", start_at, end_at)
    assert len(verified_books) == 1

    risk_config = RiskConfig("main", 10_000.0, 0.01, 0.2)
    repository.save_risk_config(risk_config)
    assert repository.get_risk_config("main") == risk_config
    repository.save_setting("active_account_id", "main")
    assert repository.get_setting("active_account_id", "fallback") == "main"
    engine.dispose()


def test_repository_persists_and_loads_funding_events_by_venue_and_time() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)
    repository = MarketRepository(sessions)
    now = datetime.now(UTC)
    event = FundingEvent(
        source="binance",
        instrument="BTC-USDC-PERP",
        timestamp=now,
        funding_rate=0.0001,
        reference_price=100_000.0,
        price_basis="mark",
        retrieved_at=now + timedelta(seconds=1),
        rate_type="Regular",
        raw_payload={"symbol": "BTCUSDC", "fundingRate": "0.0001"},
    )
    repository.save_funding_events((event,))
    repository.save_funding_events((event,))

    with sessions() as session:
        count = session.scalar(select(func.count()).select_from(FundingEventRecord))
    assert count == 1

    loaded = repository.historical_funding_events(
        "binance", now - timedelta(seconds=1), now + timedelta(seconds=2)
    )
    assert loaded == (event,)
    assert (
        repository.historical_funding_events(
            "hyperliquid", now - timedelta(seconds=1), now + timedelta(seconds=2)
        )
        == ()
    )
    assert repository.historical_funding_events("binance", now, now + timedelta(seconds=2)) == (
        event,
    )
    assert repository.historical_funding_events("binance", now - timedelta(seconds=1), now) == ()
    engine.dispose()



def test_historical_execution_quotes_reject_invalid_bounds_and_limit() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    repository = MarketRepository(sessionmaker(bind=engine, expire_on_commit=False))
    now = datetime.now(UTC)
    with pytest.raises(ValueError, match="aware and increasing"):
        repository.historical_execution_quotes(
            "hyperliquid", now, now - timedelta(seconds=1)
        )
    with pytest.raises(ValueError, match="limit"):
        repository.historical_execution_quotes(
            "hyperliquid", now - timedelta(days=1), now, limit=0
        )
    engine.dispose()
