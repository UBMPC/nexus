from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from typing import Literal

from nexus.domain.indicators import IndicatorSet
from nexus.domain.market_data import MarketSnapshot

Direction = Literal["LONG", "SHORT", "NO_TRADE"]
SignalStatus = Literal["ACTIVE", "NO_TRADE", "EXPIRED", "INVALIDATED", "SUSPENDED", "SUPERSEDED"]


@dataclass(frozen=True, slots=True)
class TradingSignal:
    instrument: str
    source: str
    direction: Direction
    generated_at: datetime
    based_on_candle_at: datetime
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
    market_regime: str
    support: float
    resistance: float
    range_position: float
    volatility_pct: float
    status: SignalStatus = "ACTIVE"


def _validate_signal_inputs(snapshot: MarketSnapshot, indicators: IndicatorSet) -> None:
    """Fail closed when prices, features or decision timestamps are not usable."""
    if not snapshot.candles:
        raise ValueError("Signal generation requires at least one completed candle")
    if snapshot.received_at.tzinfo is None or snapshot.candles[-1].timestamp.tzinfo is None:
        raise ValueError("Signal timestamps must be timezone-aware")
    if not isfinite(snapshot.mid_price) or snapshot.mid_price <= 0:
        raise ValueError("Signal reference price must be finite and positive")

    required = (
        indicators.ema_fast,
        indicators.ema_slow,
        indicators.rsi,
        indicators.atr,
        indicators.volume_ratio,
        indicators.support,
        indicators.resistance,
        indicators.range_position,
        indicators.volatility_pct,
    )
    optional = (
        indicators.book_imbalance,
        indicators.ema_5m_fast,
        indicators.ema_5m_slow,
        indicators.rsi_5m,
        indicators.ema_15m_fast,
        indicators.ema_15m_slow,
        indicators.rsi_15m,
    )
    if not all(isfinite(value) for value in required):
        raise ValueError("Signal features contain a non-finite value")
    if any(value is not None and not isfinite(value) for value in optional):
        raise ValueError("Optional signal features contain a non-finite value")
    if any(value <= 0 for value in (indicators.ema_fast, indicators.ema_slow)) or any(
        value is not None and value <= 0
        for value in (
            indicators.ema_5m_fast,
            indicators.ema_5m_slow,
            indicators.ema_15m_fast,
            indicators.ema_15m_slow,
        )
    ):
        raise ValueError("EMA features must be finite and positive")
    if indicators.atr <= 0 or indicators.volume_ratio < 0:
        raise ValueError("ATR and volume ratio must be valid positive/non-negative values")
    if not 0 <= indicators.rsi <= 100 or any(
        value is not None and not 0 <= value <= 100
        for value in (indicators.rsi_5m, indicators.rsi_15m)
    ):
        raise ValueError("RSI features must be between 0 and 100")
    if indicators.book_imbalance is not None and not -1 <= indicators.book_imbalance <= 1:
        raise ValueError("Order-book imbalance must be between -1 and 1")
    if not 0 <= indicators.range_position <= 1 or indicators.volatility_pct <= 0:
        raise ValueError("Range position or volatility is outside valid bounds")
    if not indicators.support < snapshot.mid_price < indicators.resistance:
        raise ValueError("Support and resistance must bracket the reference price")


def generate_signal(snapshot: MarketSnapshot, indicators: IndicatorSet) -> TradingSignal:
    _validate_signal_inputs(snapshot, indicators)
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
        and indicators.market_regime == "TRENDING_UP"
        and indicators.range_position <= 0.85
        and indicators.volume_ratio >= 0.8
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
        and (indicators.book_imbalance is not None and indicators.book_imbalance >= 0.05)
    )
    short_setup = (
        mtf_ready
        and indicators.market_regime == "TRENDING_DOWN"
        and indicators.range_position >= 0.15
        and indicators.volume_ratio >= 0.8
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
        and (indicators.book_imbalance is not None and indicators.book_imbalance <= -0.05)
    )
    reasons: list[str] = []
    if long_setup:
        direction: Direction = "LONG"
        reasons.extend(
            (
                "1m EMA 9 above EMA 21 with bullish RSI momentum",
                "5m and 15m trend direction agree with the 1m setup",
                f"Market regime TRENDING_UP; range position {indicators.range_position:.0%}",
                f"Nearest support {indicators.support:.2f}; resistance {indicators.resistance:.2f}",
            )
        )
        stop = max(price - 1.5 * indicators.atr, indicators.support - 0.2 * indicators.atr)
        risk = price - stop
        target_1 = (
            indicators.resistance
            if risk <= indicators.resistance - price <= 2.0 * risk
            else price + risk
        )
        target_2 = price + 2.0 * risk
    elif short_setup:
        direction = "SHORT"
        reasons.extend(
            (
                "1m EMA 9 below EMA 21 with bearish RSI momentum",
                "5m and 15m trend direction agree with the 1m setup",
                f"Market regime TRENDING_DOWN; range position {indicators.range_position:.0%}",
                f"Nearest support {indicators.support:.2f}; resistance {indicators.resistance:.2f}",
            )
        )
        stop = min(price + 1.5 * indicators.atr, indicators.resistance + 0.2 * indicators.atr)
        risk = stop - price
        target_1 = (
            indicators.support if risk <= price - indicators.support <= 2.0 * risk else price - risk
        )
        target_2 = price - 2.0 * risk
    else:
        direction, stop, target_1, target_2 = "NO_TRADE", None, None, None
        if not mtf_ready:
            reasons.append("Insufficient completed 5m/15m history for multi-timeframe confirmation")
        elif indicators.market_regime in ("RANGING", "TRANSITIONAL"):
            reasons.append(
                f"Market regime is {indicators.market_regime}; trend-following entry is withheld"
            )
        elif indicators.market_regime == "INSUFFICIENT_DATA":
            reasons.append("Insufficient market history to classify the market regime")
        elif indicators.book_imbalance is None:
            reasons.append("Order-book depth is unavailable; signal generation is withheld")
        elif indicators.volume_ratio < 0.8:
            reasons.append("Volume is below 80% of the recent 20-candle average; entry is withheld")
        elif indicators.range_position > 0.85:
            reasons.append(
                "Price is too close to the upper edge of its recent range for a fresh long"
            )
        elif indicators.range_position < 0.15:
            reasons.append(
                "Price is too close to the lower edge of its recent range for a fresh short"
            )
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
        score = 25
        score += 15 if indicators.ema_5m_fast != indicators.ema_5m_slow else 0
        score += 15 if indicators.ema_15m_fast != indicators.ema_15m_slow else 0
        score += 15 if 0.8 <= indicators.volume_ratio <= 2.5 else 0
        score += (
            10
            if (55 <= indicators.rsi <= 68 if direction == "LONG" else 32 <= indicators.rsi <= 45)
            else 0
        )
        score += 10 if indicators.book_imbalance is not None else 0
        score += 10 if 0.15 <= indicators.range_position <= 0.85 else 0
    return TradingSignal(
        instrument=snapshot.instrument,
        source=snapshot.source,
        direction=direction,
        generated_at=snapshot.received_at,
        based_on_candle_at=snapshot.candles[-1].timestamp,
        observed_price=price,
        entry=price if direction != "NO_TRADE" else None,
        stop=stop,
        target_1=target_1,
        target_2=target_2,
        rationale=tuple(reasons),
        quality_score=score,
        expires_at=snapshot.candles[-1].timestamp + timedelta(minutes=6),
        invalidation="Invalidate if price crosses the stop or EMA 9/21 trend alignment reverses.",
        actionability="REQUIRES_RISK_APPROVAL" if direction != "NO_TRADE" else "NO_TRADE",
        status="ACTIVE" if direction != "NO_TRADE" else "NO_TRADE",
        market_regime=indicators.market_regime,
        support=indicators.support,
        resistance=indicators.resistance,
        range_position=indicators.range_position,
        volatility_pct=indicators.volatility_pct,
    )
