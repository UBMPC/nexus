from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

from nexus.domain.indicators import IndicatorSet
from nexus.domain.market_data import MarketSnapshot

Direction = Literal["LONG", "SHORT", "NO_TRADE"]


@dataclass(frozen=True, slots=True)
class TradingSignal:
    instrument: str
    source: str
    direction: Direction
    generated_at: datetime
    observed_price: float
    entry: float | None
    stop: float | None
    target_1: float | None
    target_2: float | None
    rationale: tuple[str, ...]
    quality_score: int
    expires_at: datetime
    invalidation: str
    actionability: str


def generate_signal(snapshot: MarketSnapshot, indicators: IndicatorSet) -> TradingSignal:
    price = snapshot.mid_price
    long_setup = indicators.ema_fast > indicators.ema_slow and 52 <= indicators.rsi <= 72
    short_setup = indicators.ema_fast < indicators.ema_slow and 28 <= indicators.rsi <= 48
    reasons: list[str] = []
    if long_setup:
        direction: Direction = "LONG"
        reasons.extend(
            ("EMA 9 above EMA 21", f"RSI {indicators.rsi:.1f} supports bullish momentum")
        )
        stop = price - 1.5 * indicators.atr
        risk = price - stop
        target_1, target_2 = price + risk, price + 2.0 * risk
    elif short_setup:
        direction = "SHORT"
        reasons.extend(
            ("EMA 9 below EMA 21", f"RSI {indicators.rsi:.1f} supports bearish momentum")
        )
        stop = price + 1.5 * indicators.atr
        risk = stop - price
        target_1, target_2 = price - risk, price - 2.0 * risk
    else:
        direction, stop, target_1, target_2 = "NO_TRADE", None, None, None
        reasons.append("Trend and momentum conditions are not aligned")
    if indicators.volume_ratio < 0.8:
        reasons.append("Volume is below 80% of the recent 20-candle average")
    score = 0
    if direction != "NO_TRADE":
        score = 35 + (25 if indicators.ema_fast != indicators.ema_slow else 0)
        score += 20 if 0.8 <= indicators.volume_ratio <= 2.5 else 0
        score += (
            20
            if (
                55 <= indicators.rsi <= 68
                if direction == "LONG"
                else 32 <= indicators.rsi <= 45
            )
            else 0
        )
    return TradingSignal(
        snapshot.instrument,
        snapshot.source,
        direction,
        snapshot.received_at,
        price,
        price if direction != "NO_TRADE" else None,
        stop,
        target_1,
        target_2,
        tuple(reasons),
        score,
        snapshot.received_at + timedelta(minutes=5),
        "Invalidate if price crosses the stop or EMA 9/21 trend alignment reverses.",
        "REQUIRES_RISK_APPROVAL" if direction != "NO_TRADE" else "NO_TRADE",
    )
