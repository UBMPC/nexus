from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from math import isfinite

from nexus.domain.market_data import Candle


@dataclass(frozen=True, slots=True)
class IndicatorSet:
    ema_fast: float
    ema_slow: float
    rsi: float
    atr: float
    volume_ratio: float


def ema(values: list[float], period: int) -> float:
    if period < 1 or len(values) < period:
        raise ValueError("Insufficient values for EMA")
    alpha = 2.0 / (period + 1.0)
    result = sum(values[:period]) / period
    for value in values[period:]:
        result = value * alpha + result * (1.0 - alpha)
    return result


def rsi(values: list[float], period: int = 14) -> float:
    if len(values) <= period:
        raise ValueError("Insufficient values for RSI")
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    gains = [max(change, 0.0) for change in changes[-period:]]
    losses = [max(-change, 0.0) for change in changes[-period:]]
    average_gain, average_loss = sum(gains) / period, sum(losses) / period
    if average_loss == 0:
        return 100.0 if average_gain > 0 else 50.0
    relative_strength = average_gain / average_loss
    return 100.0 - (100.0 / (1.0 + relative_strength))


def atr(candles: tuple[Candle, ...], period: int = 14) -> float:
    if len(candles) <= period:
        raise ValueError("Insufficient candles for ATR")
    ranges = [
        max(
            current.high - current.low,
            abs(current.high - previous.close),
            abs(current.low - previous.close),
        )
        for previous, current in pairwise(candles)
    ]
    return sum(ranges[-period:]) / period


def calculate_indicators(candles: tuple[Candle, ...]) -> IndicatorSet:
    closes, volumes = [c.close for c in candles], [c.volume for c in candles]
    fast, slow = ema(closes, 9), ema(closes, 21)
    momentum, volatility = rsi(closes, 14), atr(candles, 14)
    baseline = sum(volumes[-21:-1]) / 20
    volume_ratio = volumes[-1] / baseline if baseline > 0 else 0.0
    if not all(isfinite(value) for value in (fast, slow, momentum, volatility, volume_ratio)):
        raise ValueError("Indicator calculation produced a non-finite value")
    return IndicatorSet(fast, slow, momentum, volatility, volume_ratio)
