from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from math import isfinite
from typing import Any, Protocol

from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.market_data import Candle, Source
from nexus.domain.production_replay import (
    MIN_PRODUCTION_HISTORY_CANDLES,
    HistoricalOrderBookSnapshot,
    ProductionReplayResult,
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

    def coverage(
        self,
        *,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        max_book_age_seconds: float = 10.0,
    ) -> dict[str, Any]:
        """Report persisted candle continuity and fresh-book decision coverage."""
        if start_at.utcoffset() is None or end_at.utcoffset() is None or start_at >= end_at:
            raise ValueError("Coverage bounds must be timezone-aware and increasing")
        start_utc, end_utc = start_at.astimezone(UTC), end_at.astimezone(UTC)
        if any(value.second or value.microsecond for value in (start_utc, end_utc)):
            raise ValueError("Coverage bounds must align to UTC one-minute boundaries")
        duration_seconds = (end_utc - start_utc).total_seconds()
        if duration_seconds % 60:
            raise ValueError("Coverage interval must contain a whole number of minutes")
        if not isfinite(max_book_age_seconds) or max_book_age_seconds <= 0:
            raise ValueError("Maximum order-book age must be finite and positive")

        candles, order_books = self.repository.historical_replay_data(
            source,
            start_utc,
            end_utc,
            candle_limit=500_000,
            order_book_limit=2_000_000,
        )
        expected = int(duration_seconds // 60)
        invalid_candles = 0
        for candle in candles:
            try:
                candle.validate()
            except ValueError:
                invalid_candles += 1

        available_times = {candle.timestamp for candle in candles}
        missing_intervals = sum(
            start_utc + timedelta(minutes=minute) not in available_times
            for minute in range(expected)
        )

        complete = bool(
            len(candles) == expected
            and candles
            and candles[0].timestamp == start_utc
            and candles[-1].timestamp + timedelta(minutes=1) == end_utc
            and missing_intervals == 0
        )
        valid_books: list[HistoricalOrderBookSnapshot] = []
        invalid_books = 0
        mismatched_book_sources = 0
        for book in order_books:
            if book.source != source:
                mismatched_book_sources += 1
                continue
            try:
                book.validate()
            except ValueError:
                invalid_books += 1
                continue
            valid_books.append(book)
        valid_books.sort(key=lambda book: book.timestamp)
        book_times = [book.timestamp.astimezone(UTC) for book in valid_books]

        decisions = max(0, len(candles) - MIN_PRODUCTION_HISTORY_CANDLES)
        decisions_with_book = 0
        for index in range(MIN_PRODUCTION_HISTORY_CANDLES - 1, len(candles) - 1):
            decision_at = candles[index].timestamp + timedelta(minutes=1)
            book_index = bisect_right(book_times, decision_at) - 1
            if book_index >= 0:
                age = (decision_at - book_times[book_index]).total_seconds()
                if 0 <= age <= max_book_age_seconds:
                    decisions_with_book += 1

        return {
            "source": source,
            "requested_start_at": start_utc.isoformat(),
            "requested_end_at": end_utc.isoformat(),
            "expected_candle_count": expected,
            "available_candle_count": len(candles),
            "candle_coverage_pct": min(100.0, len(candles) / expected * 100.0),
            "first_candle_at": candles[0].timestamp.isoformat() if candles else None,
            "last_candle_at": candles[-1].timestamp.isoformat() if candles else None,
            "missing_minute_intervals": missing_intervals,
            "invalid_candle_count": invalid_candles,
            "interval_complete": complete,
            "minimum_history_met": len(candles) >= MIN_PRODUCTION_HISTORY_CANDLES + 6,
            "order_book_observation_count": len(order_books),
            "valid_order_book_observation_count": len(valid_books),
            "invalid_order_book_observation_count": invalid_books,
            "mismatched_order_book_source_count": mismatched_book_sources,
            "candidate_decision_boundary_count": decisions,
            "boundaries_with_fresh_book": decisions_with_book,
            "boundaries_missing_fresh_book": decisions - decisions_with_book,
            "fresh_book_boundary_coverage_pct": (
                decisions_with_book / decisions * 100.0 if decisions else 0.0
            ),
            "max_book_age_seconds": max_book_age_seconds,
            "replay_ready": bool(
                complete
                and len(candles) >= MIN_PRODUCTION_HISTORY_CANDLES + 6
                and valid_books
                and decisions_with_book > 0
                and invalid_candles == 0
                and invalid_books == 0
                and mismatched_book_sources == 0
            ),
        }

    def run(
        self,
        *,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        risk_config: RiskConfig,
        costs: ExecutionCostModel,
    ) -> HistoricalBacktestRun:
        costs.validate()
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

        candles, order_books = self.repository.historical_replay_data(source, start_utc, end_utc)
        expected_candles = int(duration_seconds // 60)
        if len(candles) < MIN_PRODUCTION_HISTORY_CANDLES + 6:
            raise ValueError("Insufficient candle history for a complete production signal replay")
        if not candles or candles[0].timestamp != start_utc:
            raise ValueError("Historical candle data does not cover the requested start boundary")
        actual_end = candles[-1].timestamp + timedelta(minutes=1)
        if actual_end != end_utc or len(candles) != expected_candles:
            raise ValueError("Historical candles do not cover the complete requested interval")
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
