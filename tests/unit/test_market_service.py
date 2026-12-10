import asyncio
from datetime import UTC, datetime, timedelta
from typing import NoReturn

import pytest

from nexus.application.market_service import MarketService
from nexus.domain.market_data import Candle, MarketSnapshot


def make_snapshot(source: str) -> MarketSnapshot:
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
    return MarketSnapshot(source, "BTC-USDC-PERP", now, 140.0, candles)  # type: ignore[arg-type]


class StubAdapter:
    def __init__(
        self, snapshot: MarketSnapshot | None = None, error: Exception | None = None
    ) -> None:
        self.snapshot, self.error, self.calls = snapshot, error, 0

    async def fetch_snapshot(self, limit: int = 300) -> MarketSnapshot:
        self.calls += 1
        if self.error is not None:
            raise self.error
        assert self.snapshot is not None
        return self.snapshot


def test_healthy_hyperliquid_does_not_query_binance() -> None:
    primary = StubAdapter(make_snapshot("hyperliquid"))
    fallback = StubAdapter(error=AssertionError("fallback must remain idle"))
    service = MarketService(primary, fallback)

    asyncio.run(service.poll_once())

    assert primary.calls == 1
    assert fallback.calls == 0
    snapshot = service.current_snapshot()
    assert snapshot is not None
    assert snapshot.source == "hyperliquid"


def test_binance_is_used_only_after_primary_failure() -> None:
    primary = StubAdapter(error=RuntimeError("Hyperliquid unavailable"))
    fallback = StubAdapter(make_snapshot("binance"))
    service = MarketService(primary, fallback)

    asyncio.run(service.poll_once())

    snapshot = service.current_snapshot()
    assert snapshot is not None
    assert snapshot.source == "binance"
    assert service.feed_status().fallback_active
    assert "Hyperliquid" in (service.feed_status().last_error or "")



def test_transient_analysis_failure_retries_same_candle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = __import__(
        "nexus.application.market_service", fromlist=["calculate_indicators"]
    ).calculate_indicators
    calls = 0

    def fail_once(
        candles: tuple[Candle, ...], book_imbalance: float | None = None
    ):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise ValueError("temporary indicator failure")
        return original(candles, book_imbalance)

    monkeypatch.setattr("nexus.application.market_service.calculate_indicators", fail_once)
    snapshot = make_snapshot("hyperliquid")
    primary = StubAdapter(snapshot)
    fallback = StubAdapter(error=AssertionError("analysis failure must not trigger failover"))
    service = MarketService(primary, fallback)

    asyncio.run(service.poll_once())
    assert service.latest_signal is None
    assert "temporary indicator failure" in (service.last_analysis_error or "")

    asyncio.run(service.poll_once())

    assert calls == 2
    assert service.latest_signal is not None
    assert service.latest_risk is not None
    assert service.last_analysis_error is None
    assert primary.calls == 2
    assert fallback.calls == 0


def test_analysis_failure_does_not_trigger_exchange_failover(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_analysis(
        _candles: tuple[Candle, ...], _book_imbalance: float | None = None
    ) -> NoReturn:
        raise ValueError("synthetic analysis failure")

    monkeypatch.setattr("nexus.application.market_service.calculate_indicators", fail_analysis)
    primary = StubAdapter(make_snapshot("hyperliquid"))
    fallback = StubAdapter(error=AssertionError("analysis failure must not activate fallback"))
    service = MarketService(primary, fallback)

    asyncio.run(service.poll_once())

    assert primary.calls == 1
    assert fallback.calls == 0
    assert service.feed_status().active_source == "hyperliquid"
    assert "synthetic analysis failure" in (service.last_analysis_error or "")
