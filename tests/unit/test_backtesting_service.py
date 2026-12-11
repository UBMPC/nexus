from datetime import UTC, datetime, timedelta

import pytest

from nexus.application.backtesting_service import HistoricalBacktestService
from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.market_data import Candle, Source
from nexus.domain.production_replay import HistoricalOrderBookSnapshot
from nexus.domain.risk import RiskConfig


class StubReplayRepository:
    def __init__(
        self,
        candles: tuple[Candle, ...],
        order_books: tuple[HistoricalOrderBookSnapshot, ...],
    ) -> None:
        self.candles = candles
        self.order_books = order_books
        self.requested_source: Source | None = None

    def historical_replay_data(
        self,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        *,
        candle_limit: int = 100_000,
        order_book_limit: int = 500_000,
    ) -> tuple[tuple[Candle, ...], tuple[HistoricalOrderBookSnapshot, ...]]:
        self.requested_source = source
        return self.candles, self.order_books


def dataset(
    count: int,
) -> tuple[tuple[Candle, ...], tuple[HistoricalOrderBookSnapshot, ...]]:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    candles = tuple(
        Candle(
            start + timedelta(minutes=index),
            100.0,
            101.0,
            99.0,
            100.0,
            10.0,
        )
        for index in range(count)
    )
    books = tuple(
        HistoricalOrderBookSnapshot(
            source="hyperliquid",
            timestamp=candle.timestamp + timedelta(minutes=1),
            best_bid=99.99,
            best_ask=100.01,
            bid_depth=10.0,
            ask_depth=10.0,
        )
        for candle in candles
    )
    return candles, books


def test_historical_backtest_service_runs_source_isolated_dataset() -> None:
    candles, books = dataset(336)
    repository = StubReplayRepository(candles, books)
    service = HistoricalBacktestService(repository)

    run = service.run(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
        risk_config=RiskConfig("main", 10_000.0, 0.01, 0.2),
        costs=ExecutionCostModel(2.0, 1.0, 1.0),
    )

    assert repository.requested_source == "hyperliquid"
    assert run.source == "hyperliquid"
    assert run.candle_count == 336
    assert run.order_book_count == 336
    assert run.actual_start_at == candles[0].timestamp
    assert run.actual_end_at == candles[-1].timestamp + timedelta(minutes=1)
    assert run.result.decisions == 6


def test_historical_backtest_service_rejects_incomplete_candle_interval() -> None:
    candles, books = dataset(337)
    repository = StubReplayRepository(candles[:-1], books)
    service = HistoricalBacktestService(repository)

    with pytest.raises(ValueError, match="complete requested interval"):
        service.run(
            source="hyperliquid",
            start_at=candles[0].timestamp,
            end_at=candles[-1].timestamp + timedelta(minutes=1),
            risk_config=RiskConfig("main", 10_000.0, 0.01, 0.2),
            costs=ExecutionCostModel(2.0, 1.0, 1.0),
        )


def test_historical_backtest_service_requires_risk_configuration() -> None:
    candles, books = dataset(336)
    service = HistoricalBacktestService(StubReplayRepository(candles, books))

    with pytest.raises(ValueError, match="complete manual risk configuration"):
        service.run(
            source="hyperliquid",
            start_at=candles[0].timestamp,
            end_at=candles[-1].timestamp + timedelta(minutes=1),
            risk_config=RiskConfig(),
            costs=ExecutionCostModel(2.0, 1.0, 1.0),
        )


def test_coverage_reports_complete_candles_and_fresh_book_decisions() -> None:
    candles, books = dataset(400)
    coverage = HistoricalBacktestService(StubReplayRepository(candles, books)).coverage(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
    )

    assert coverage["interval_complete"] is True
    assert coverage["replay_ready"] is True
    assert coverage["available_candle_count"] == 400
    assert coverage["expected_candle_count"] == 400
    assert coverage["candidate_decision_boundary_count"] == 70
    assert coverage["boundaries_with_fresh_book"] == 70
    assert coverage["fresh_book_boundary_coverage_pct"] == pytest.approx(100.0)


def test_coverage_detects_missing_candle_and_refuses_replay_ready_status() -> None:
    candles, books = dataset(400)
    incomplete = candles[:200] + candles[201:]
    coverage = HistoricalBacktestService(StubReplayRepository(incomplete, books)).coverage(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
    )

    assert coverage["interval_complete"] is False
    assert coverage["replay_ready"] is False
    assert coverage["missing_minute_intervals"] == 1
    assert coverage["available_candle_count"] == 399


def test_coverage_distinguishes_stale_book_data_from_candle_coverage() -> None:
    candles, books = dataset(400)
    coverage = HistoricalBacktestService(StubReplayRepository(candles, books[:1])).coverage(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
    )

    assert coverage["interval_complete"] is True
    assert coverage["boundaries_with_fresh_book"] == 0
    assert coverage["boundaries_missing_fresh_book"] == 70
    assert coverage["fresh_book_boundary_coverage_pct"] == 0.0
    assert coverage["replay_ready"] is False


@pytest.mark.parametrize("missing_edge", ["leading", "trailing"])
def test_coverage_counts_missing_interval_edges(missing_edge: str) -> None:
    candles, books = dataset(400)
    incomplete = candles[1:] if missing_edge == "leading" else candles[:-1]
    coverage = HistoricalBacktestService(StubReplayRepository(incomplete, books)).coverage(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
    )

    assert coverage["interval_complete"] is False
    assert coverage["missing_minute_intervals"] == 1



def test_coverage_rejects_order_book_observations_from_another_venue() -> None:
    candles, books = dataset(400)
    foreign_books = tuple(
        HistoricalOrderBookSnapshot(
            source="binance_btcusdc",
            timestamp=book.timestamp,
            best_bid=book.best_bid,
            best_ask=book.best_ask,
            bid_depth=book.bid_depth,
            ask_depth=book.ask_depth,
        )
        for book in books
    )
    coverage = HistoricalBacktestService(
        StubReplayRepository(candles, foreign_books)
    ).coverage(
        source="hyperliquid",
        start_at=candles[0].timestamp,
        end_at=candles[-1].timestamp + timedelta(minutes=1),
    )

    assert coverage["mismatched_order_book_source_count"] == 400
    assert coverage["boundaries_with_fresh_book"] == 0
    assert coverage["replay_ready"] is False
