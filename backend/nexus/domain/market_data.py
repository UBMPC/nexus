from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from math import isfinite
from typing import Literal

Source = Literal["hyperliquid", "binance"]
INSTRUMENT = "BTC-USDC-PERP"


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True, slots=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

    def validate(self) -> None:
        values = (self.open, self.high, self.low, self.close, self.volume)
        if not all(isfinite(value) for value in values):
            raise ValueError("Candle contains a non-finite value")
        if min(self.open, self.high, self.low, self.close) <= 0 or self.volume < 0:
            raise ValueError("Candle contains invalid price or volume")
        if self.high < max(self.open, self.close, self.low) or self.low > min(
            self.open, self.close, self.high
        ):
            raise ValueError("Candle OHLC values are inconsistent")
        if self.timestamp.tzinfo is None:
            raise ValueError("Candle timestamp must be timezone-aware")


@dataclass(frozen=True, slots=True)
class MarketSnapshot:
    source: Source
    instrument: str
    received_at: datetime
    mid_price: float
    candles: tuple[Candle, ...]
    best_bid: float | None = None
    best_ask: float | None = None
    bid_depth: float | None = None
    ask_depth: float | None = None
    book_received_at: datetime | None = None

    @property
    def book_observed_at(self) -> datetime:
        return self.book_received_at or self.received_at

    @property
    def book_imbalance(self) -> float | None:
        if self.bid_depth is None or self.ask_depth is None:
            return None
        total = self.bid_depth + self.ask_depth
        return (self.bid_depth - self.ask_depth) / total if total > 0 else None

    def validate(self, now: datetime | None = None) -> None:
        now = now or utc_now()
        if self.source not in ("hyperliquid", "binance"):
            raise ValueError("Unexpected market-data venue")
        if self.instrument != INSTRUMENT:
            raise ValueError("Unexpected instrument identity")
        if self.received_at.tzinfo is None or self.received_at > now:
            raise ValueError("Invalid market-data receipt timestamp")
        if not isfinite(self.mid_price) or self.mid_price <= 0:
            raise ValueError("Invalid market mid price")
        book = (self.best_bid, self.best_ask, self.bid_depth, self.ask_depth)
        if any(value is not None for value in book):
            if any(value is None for value in book):
                raise ValueError("Order-book snapshot is incomplete")
            bid, ask, bid_size, ask_size = book
            if bid is None or ask is None or bid_size is None or ask_size is None:
                raise ValueError("Order-book snapshot is incomplete")
            if not all(isfinite(value) for value in (bid, ask, bid_size, ask_size)):
                raise ValueError("Order-book values contain a non-finite number")
            if bid <= 0 or ask < bid or bid_size < 0 or ask_size < 0:
                raise ValueError("Order-book values are invalid")
            if not bid <= self.mid_price <= ask:
                raise ValueError("Mid price is outside the best bid/ask")
            if (
                self.book_observed_at.tzinfo is None
                or self.book_observed_at > self.received_at
                or self.book_observed_at > now
            ):
                raise ValueError("Invalid order-book receipt timestamp")
        if len(self.candles) < 30:
            raise ValueError("Insufficient candle history")
        previous: datetime | None = None
        for candle in self.candles:
            candle.validate()
            if candle.timestamp > now:
                raise ValueError("Candle timestamp is in the future")
            if previous is not None:
                if candle.timestamp <= previous:
                    raise ValueError("Candle timestamps are not strictly increasing")
                if (candle.timestamp - previous).total_seconds() > 90:
                    raise ValueError("Candle history contains a one-minute data gap")
            previous = candle.timestamp
        if (now - self.candles[-1].timestamp).total_seconds() > 120:
            raise ValueError("Latest completed candle is stale")


@dataclass(frozen=True, slots=True)
class FeedStatus:
    active_source: Source | None
    primary_healthy: bool
    fallback_active: bool
    last_success_at: datetime | None
    last_error: str | None
    recovery_confirmations: int
