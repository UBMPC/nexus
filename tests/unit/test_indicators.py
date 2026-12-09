from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.indicators import atr, calculate_indicators, ema, resample_candles, rsi
from nexus.domain.market_data import Candle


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
    history = make_candles(500)
    five_minute = resample_candles(history, 5)
    fifteen_minute = resample_candles(history, 15)

    assert len(five_minute) == 100
    assert len(fifteen_minute) == 33
    indicators = calculate_indicators(history)
    assert indicators.ema_5m_fast is not None
    assert indicators.ema_15m_fast is not None
