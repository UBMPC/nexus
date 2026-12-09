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

    def validate(self, now: datetime | None = None) -> None:
        now = now or utc_now()
        if self.instrument != INSTRUMENT:
            raise ValueError("Unexpected instrument identity")
        if self.received_at.tzinfo is None or self.received_at > now:
            raise ValueError("Invalid market-data receipt timestamp")
        if not isfinite(self.mid_price) or self.mid_price <= 0:
            raise ValueError("Invalid market mid price")
        if len(self.candles) < 30:
            raise ValueError("Insufficient candle history")
        previous: datetime | None = None
        for candle in self.candles:
            candle.validate()
            if previous is not None and candle.timestamp <= previous:
                raise ValueError("Candle timestamps are not strictly increasing")
            previous = candle.timestamp
        if (now - self.candles[-1].timestamp).total_seconds() > 120:
            raise ValueError("Latest candle is stale")


@dataclass(frozen=True, slots=True)
class FeedStatus:
    active_source: Source | None
    primary_healthy: bool
    fallback_active: bool
    last_success_at: datetime | None
    last_error: str | None
    recovery_confirmations: int
