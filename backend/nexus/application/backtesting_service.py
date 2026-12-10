from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol

from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.market_data import Candle, Source
from nexus.domain.production_replay import (
    MIN_PRODUCTION_HISTORY_CANDLES,
    ProductionReplayResult,
    HistoricalOrderBookSnapshot,
    replay_production_signal_series,
)
from nexus.domain.risk import RiskConfig


class HistoricalReplayRepository(Protocol):
    def historical_replay_data(
        self,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        *,
        candle_limit: int = 100_000,
        order_book_limit: int = 500_000,
    ) -> tuple[tuple[Candle, ...], tuple[HistoricalOrderBookSnapshot, ...]]: ...


@dataclass(frozen=True, slots=True)
class HistoricalBacktestRun:
    source: Source
    requested_start_at: datetime
    requested_end_at: datetime
    actual_start_at: datetime
    actual_end_at: datetime
    candle_count: int
    order_book_count: int
    result: ProductionReplayResult


class HistoricalBacktestService:
    """Orchestrate source-isolated, production-path replay over persisted observations."""

    def __init__(self, repository: HistoricalReplayRepository) -> None:
        self.repository = repository

    def run(
        self,
        *,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        risk_config: RiskConfig,
        costs: ExecutionCostModel,
    ) -> HistoricalBacktestRun:
        if start_at.utcoffset() is None or end_at.utcoffset() is None or start_at >= end_at:
            raise ValueError("Backtest bounds must be timezone-aware and increasing")
        start_utc, end_utc = start_at.astimezone(UTC), end_at.astimezone(UTC)
        if any(value.second or value.microsecond for value in (start_utc, end_utc)):
            raise ValueError("Backtest bounds must align to UTC one-minute boundaries")
        duration_seconds = (end_utc - start_utc).total_seconds()
        if duration_seconds % 60:
            raise ValueError("Backtest interval must contain a whole number of minutes")
        if any(
            value is None
            for value in (
                risk_config.account_id,
                risk_config.configured_capital,
                risk_config.risk_fraction,
                risk_config.max_notional_fraction,
            )
        ):
            raise ValueError("A complete manual risk configuration is required for replay")

        candles, order_books = self.repository.historical_replay_data(
            source, start_utc, end_utc
        )
        expected_candles = int(duration_seconds // 60)
        if len(candles) < MIN_PRODUCTION_HISTORY_CANDLES + 6:
            raise ValueError("Insufficient candle history for a complete production signal replay")
        if not candles or candles[0].timestamp != start_utc:
            raise ValueError("Historical candle data does not cover the requested start boundary")
        actual_end = candles[-1].timestamp.replace(second=0, microsecond=0)
        actual_end = actual_end.replace()  # Keep the aware timezone without changing the instant.
        from datetime import timedelta

        actual_end += timedelta(minutes=1)
        if actual_end != end_utc or len(candles) != expected_candles:
            raise ValueError("Historical candle data does not cover the complete requested interval")
        if not order_books:
            raise ValueError("No timestamped historical order-book observations are available")

        result = replay_production_signal_series(
            candles,
            order_books,
            source=source,
            risk_config=risk_config,
            costs=costs,
        )
        return HistoricalBacktestRun(
            source=source,
            requested_start_at=start_utc,
            requested_end_at=end_utc,
            actual_start_at=candles[0].timestamp,
            actual_end_at=actual_end,
            candle_count=len(candles),
            order_book_count=len(order_books),
            result=result,
        )
