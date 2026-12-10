from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.indicators import atr, calculate_indicators, ema, resample_candles, rsi
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.signals import generate_signal


def candles(count: int = 40) -> tuple[Candle, ...]:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    return tuple(
        Candle(start + timedelta(minutes=i), 100 + i, 102 + i, 99 + i, 101 + i, 10 + i)
        for i in range(count)
    )


def test_ema_uses_recent_values() -> None:
    assert ema([1, 2, 3, 4, 5], 3) > 3


def test_rsi_handles_monotonic_rise() -> None:
    assert rsi([float(i) for i in range(20)]) == 100.0


def test_atr_is_positive() -> None:
    assert atr(candles()) > 0


def test_ema_rejects_insufficient_history() -> None:
    with pytest.raises(ValueError):
        ema([1.0, 2.0], 3)


def test_resampling_uses_only_complete_five_and_fifteen_minute_bars() -> None:
    history = candles(500)
    five_minute = resample_candles(history, 5)
    fifteen_minute = resample_candles(history, 15)

    assert len(five_minute) == 100
    assert len(fifteen_minute) == 33
    indicators = calculate_indicators(history)
    assert indicators.ema_5m_fast is not None
    assert indicators.ema_15m_fast is not None
    assert indicators.market_regime == "TRENDING_UP"
    assert indicators.support < indicators.resistance
    assert 0.0 <= indicators.range_position <= 1.0
    assert indicators.volatility_pct > 0.0


def test_signal_withholds_entry_at_recent_range_extreme() -> None:
    history = candles(500)
    now = history[-1].timestamp + timedelta(minutes=1)
    snapshot = MarketSnapshot(
        "hyperliquid", "BTC-USDC-PERP", now, history[-1].close, history, 599.9, 600.1, 12.0, 9.0
    )
    indicators = calculate_indicators(history, snapshot.book_imbalance)

    signal = generate_signal(snapshot, indicators)

    assert signal.direction == "NO_TRADE"
    assert signal.market_regime == "TRENDING_UP"
    assert any("upper edge" in reason for reason in signal.rationale)


def test_rsi_uses_wilder_smoothing_across_the_full_history() -> None:
    result = rsi([100.0, 102.0, 101.0, 103.0, 102.0, 104.0], period=2)

    assert result == pytest.approx(81.4814814815)


def test_rsi_handles_flat_and_monotonic_falling_series() -> None:
    assert rsi([100.0] * 20) == 50.0
    assert rsi([100.0 - index for index in range(20)]) == 0.0


def test_rsi_rejects_invalid_period() -> None:
    with pytest.raises(ValueError, match="Insufficient values"):
        rsi([1.0, 2.0, 3.0], period=0)


def test_atr_uses_wilder_smoothing_across_the_full_history() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    history = (
        Candle(start, 100.0, 101.0, 99.0, 100.0, 1.0),
        Candle(start + timedelta(minutes=1), 100.0, 103.0, 99.0, 102.0, 1.0),
        Candle(start + timedelta(minutes=2), 102.0, 103.0, 101.0, 102.0, 1.0),
        Candle(start + timedelta(minutes=3), 102.0, 108.0, 102.0, 107.0, 1.0),
    )

    assert atr(history, period=2) == pytest.approx(4.5)


def test_resampling_rejects_a_full_count_of_misaligned_minutes() -> None:
    start = datetime(2026, 1, 1, 0, 1, tzinfo=UTC)
    misaligned = tuple(
        Candle(start + timedelta(minutes=i), 100.0, 101.0, 99.0, 100.5, 1.0)
        for i in range(5)
    )

    assert resample_candles(misaligned, 5) == ()


def test_resampling_rejects_non_positive_interval() -> None:
    with pytest.raises(ValueError, match="positive number"):
        resample_candles(candles(5), 0)
