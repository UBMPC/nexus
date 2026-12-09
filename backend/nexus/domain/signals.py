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
    mtf_ready = all(
        value is not None
        for value in (
            indicators.ema_5m_fast,
            indicators.ema_5m_slow,
            indicators.rsi_5m,
            indicators.ema_15m_fast,
            indicators.ema_15m_slow,
            indicators.rsi_15m,
        )
    )
    long_setup = (
        mtf_ready
        and indicators.ema_fast > indicators.ema_slow
        and 52 <= indicators.rsi <= 72
        and indicators.ema_5m_fast is not None
        and indicators.ema_5m_slow is not None
        and indicators.ema_5m_fast > indicators.ema_5m_slow
        and indicators.rsi_5m is not None
        and 48 <= indicators.rsi_5m <= 72
        and indicators.ema_15m_fast is not None
        and indicators.ema_15m_slow is not None
        and indicators.ema_15m_fast > indicators.ema_15m_slow
        and indicators.rsi_15m is not None
        and 45 <= indicators.rsi_15m <= 70
        and (indicators.book_imbalance is None or indicators.book_imbalance >= -0.15)
    )
    short_setup = (
        mtf_ready
        and indicators.ema_fast < indicators.ema_slow
        and 28 <= indicators.rsi <= 48
        and indicators.ema_5m_fast is not None
        and indicators.ema_5m_slow is not None
        and indicators.ema_5m_fast < indicators.ema_5m_slow
        and indicators.rsi_5m is not None
        and 28 <= indicators.rsi_5m <= 52
        and indicators.ema_15m_fast is not None
        and indicators.ema_15m_slow is not None
        and indicators.ema_15m_fast < indicators.ema_15m_slow
        and indicators.rsi_15m is not None
        and 30 <= indicators.rsi_15m <= 55
        and (indicators.book_imbalance is None or indicators.book_imbalance <= 0.15)
    )
    reasons: list[str] = []
    if long_setup:
        direction: Direction = "LONG"
        reasons.extend(
            (
                "1m EMA 9 above EMA 21 with bullish RSI momentum",
                "5m and 15m trend direction agree with the 1m setup",
            )
        )
        stop = price - 1.5 * indicators.atr
        risk = price - stop
        target_1, target_2 = price + risk, price + 2.0 * risk
    elif short_setup:
        direction = "SHORT"
        reasons.extend(
            (
                "1m EMA 9 below EMA 21 with bearish RSI momentum",
                "5m and 15m trend direction agree with the 1m setup",
            )
        )
        stop = price + 1.5 * indicators.atr
        risk = stop - price
        target_1, target_2 = price - risk, price - 2.0 * risk
    else:
        direction, stop, target_1, target_2 = "NO_TRADE", None, None, None
        if not mtf_ready:
            reasons.append("Insufficient completed 5m/15m history for multi-timeframe confirmation")
        else:
            reasons.append(
                "Trend, momentum, higher-timeframe and order-book conditions are not aligned"
            )
    if indicators.volume_ratio < 0.8:
        reasons.append("Volume is below 80% of the recent 20-candle average")
    if indicators.book_imbalance is not None:
        reasons.append(f"Top-five-level order-book imbalance: {indicators.book_imbalance:+.2f}")
    score = 0
    if direction != "NO_TRADE":
        score = 35
        score += 15 if indicators.ema_5m_fast != indicators.ema_5m_slow else 0
        score += 15 if indicators.ema_15m_fast != indicators.ema_15m_slow else 0
        score += 15 if 0.8 <= indicators.volume_ratio <= 2.5 else 0
        score += (
            10
            if (55 <= indicators.rsi <= 68 if direction == "LONG" else 32 <= indicators.rsi <= 45)
            else 0
        )
        score += 10 if indicators.book_imbalance is not None else 0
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
