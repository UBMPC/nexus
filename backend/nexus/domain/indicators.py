from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from math import isfinite
from typing import Literal

from nexus.domain.market_data import Candle

MarketRegime = Literal[
    "TRENDING_UP", "TRENDING_DOWN", "RANGING", "TRANSITIONAL", "INSUFFICIENT_DATA"
]


@dataclass(frozen=True, slots=True)
class IndicatorSet:
    ema_fast: float
    ema_slow: float
    rsi: float
    atr: float
    volume_ratio: float
    book_imbalance: float | None
    ema_5m_fast: float | None
    ema_5m_slow: float | None
    rsi_5m: float | None
    ema_15m_fast: float | None
    ema_15m_slow: float | None
    rsi_15m: float | None
    market_regime: MarketRegime
    support: float
    resistance: float
    range_position: float
    volatility_pct: float


def ema(values: list[float], period: int) -> float:
    if period < 1 or len(values) < period:
        raise ValueError("Insufficient values for EMA")
    alpha = 2.0 / (period + 1.0)
    result = sum(values[:period]) / period
    for value in values[period:]:
        result = value * alpha + result * (1.0 - alpha)
    return result


def rsi(values: list[float], period: int = 14) -> float:
    """Return Wilder's RSI, seeded with the first period of price changes."""
    if period < 1 or len(values) <= period:
        raise ValueError("Insufficient values for RSI")
    changes = [values[index] - values[index - 1] for index in range(1, len(values))]
    gains = [max(change, 0.0) for change in changes]
    losses = [max(-change, 0.0) for change in changes]
    average_gain = sum(gains[:period]) / period
    average_loss = sum(losses[:period]) / period
    for gain, loss in zip(gains[period:], losses[period:], strict=True):
        average_gain = (average_gain * (period - 1) + gain) / period
        average_loss = (average_loss * (period - 1) + loss) / period
    if average_loss == 0:
        return 100.0 if average_gain > 0 else 50.0
    relative_strength = average_gain / average_loss
    return 100.0 - (100.0 / (1.0 + relative_strength))


def atr(candles: tuple[Candle, ...], period: int = 14) -> float:
    """Return Wilder's ATR, using every available true-range observation."""
    if period < 1 or len(candles) <= period:
        raise ValueError("Insufficient candles for ATR")
    ranges = [
        max(
            current.high - current.low,
            abs(current.high - previous.close),
            abs(current.low - previous.close),
        )
        for previous, current in pairwise(candles)
    ]
    result = sum(ranges[:period]) / period
    for true_range in ranges[period:]:
        result = (result * (period - 1) + true_range) / period
    return result


def resample_candles(candles: tuple[Candle, ...], interval_minutes: int) -> tuple[Candle, ...]:
    """Aggregate only fully populated, UTC-aligned one-minute candle buckets."""
    if interval_minutes < 1:
        raise ValueError("Resampling interval must be a positive number of minutes")
    if interval_minutes == 1:
        return candles
    if not candles:
        return ()
    interval_seconds = interval_minutes * 60
    completed_through = candles[-1].timestamp + timedelta(minutes=1)
    grouped: dict[int, list[Candle]] = {}
    for candle in candles:
        bucket = int(candle.timestamp.timestamp() // interval_seconds) * interval_seconds
        grouped.setdefault(bucket, []).append(candle)
    result: list[Candle] = []
    for bucket, rows in sorted(grouped.items()):
        expected_timestamps = tuple(
            datetime.fromtimestamp(bucket + offset * 60, UTC)
            for offset in range(interval_minutes)
        )
        actual_timestamps = tuple(row.timestamp.astimezone(UTC) for row in rows)
        if actual_timestamps != expected_timestamps:
            continue
        if bucket + interval_seconds > completed_through.timestamp():
            continue
        result.append(
            Candle(
                datetime.fromtimestamp(bucket, UTC),
                rows[0].open,
                max(row.high for row in rows),
                min(row.low for row in rows),
                rows[-1].close,
                sum(row.volume for row in rows),
            )
        )
    return tuple(result)


def calculate_indicators(
    candles: tuple[Candle, ...], book_imbalance: float | None = None
) -> IndicatorSet:
    closes, volumes = [c.close for c in candles], [c.volume for c in candles]
    fast, slow = ema(closes, 9), ema(closes, 21)
    momentum, volatility = rsi(closes, 14), atr(candles, 14)
    baseline = sum(volumes[-21:-1]) / 20
    volume_ratio = volumes[-1] / baseline if baseline > 0 else 0.0
    five_minute = resample_candles(candles, 5)
    fifteen_minute = resample_candles(candles, 15)
    ema_5m_fast = ema([c.close for c in five_minute], 9) if len(five_minute) >= 21 else None
    ema_5m_slow = ema([c.close for c in five_minute], 21) if len(five_minute) >= 21 else None
    rsi_5m = rsi([c.close for c in five_minute]) if len(five_minute) >= 15 else None
    ema_15m_fast = ema([c.close for c in fifteen_minute], 9) if len(fifteen_minute) >= 21 else None
    ema_15m_slow = ema([c.close for c in fifteen_minute], 21) if len(fifteen_minute) >= 21 else None
    rsi_15m = rsi([c.close for c in fifteen_minute]) if len(fifteen_minute) >= 15 else None
    price = closes[-1]
    recent = candles[-60:]
    range_low = min(candle.low for candle in recent)
    range_high = max(candle.high for candle in recent)
    range_span = range_high - range_low
    range_position = (price - range_low) / range_span if range_span > 0 else 0.5
    pivot_lows: list[float] = []
    pivot_highs: list[float] = []
    for index in range(3, len(candles) - 3):
        window = candles[index - 3 : index + 4]
        candidate = candles[index]
        if candidate.low == min(item.low for item in window):
            pivot_lows.append(candidate.low)
        if candidate.high == max(item.high for item in window):
            pivot_highs.append(candidate.high)
    support = max((level for level in pivot_lows if level < price), default=range_low)
    resistance = min((level for level in pivot_highs if level > price), default=range_high)
    if ema_5m_fast is None or ema_5m_slow is None or ema_15m_fast is None or ema_15m_slow is None:
        market_regime: MarketRegime = "INSUFFICIENT_DATA"
    else:
        separation = abs(ema_15m_fast - ema_15m_slow) / price
        if ema_5m_fast > ema_5m_slow and ema_15m_fast > ema_15m_slow and separation >= 0.0004:
            market_regime = "TRENDING_UP"
        elif ema_5m_fast < ema_5m_slow and ema_15m_fast < ema_15m_slow and separation >= 0.0004:
            market_regime = "TRENDING_DOWN"
        elif range_span / price <= 0.008:
            market_regime = "RANGING"
        else:
            market_regime = "TRANSITIONAL"
    volatility_pct = volatility / price
    values: tuple[float, ...] = (
        fast,
        slow,
        momentum,
        volatility,
        volume_ratio,
        support,
        resistance,
        range_position,
        volatility_pct,
    )
    if book_imbalance is not None:
        values += (book_imbalance,)
    higher_timeframes = tuple(
        value
        for value in (
            ema_5m_fast,
            ema_5m_slow,
            rsi_5m,
            ema_15m_fast,
            ema_15m_slow,
            rsi_15m,
        )
        if value is not None
    )
    if not all(isfinite(value) for value in values + higher_timeframes):
        raise ValueError("Indicator calculation produced a non-finite value")
    return IndicatorSet(
        fast,
        slow,
        momentum,
        volatility,
        volume_ratio,
        book_imbalance,
        ema_5m_fast,
        ema_5m_slow,
        rsi_5m,
        ema_15m_fast,
        ema_15m_slow,
        rsi_15m,
        market_regime,
        support,
        resistance,
        range_position,
        volatility_pct,
    )
