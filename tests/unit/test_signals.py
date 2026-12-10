from dataclasses import replace
from typing import Any, cast
from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.indicators import IndicatorSet, MarketRegime
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.signals import generate_signal


def market_snapshot() -> MarketSnapshot:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    candles = tuple(
        Candle(start + timedelta(minutes=index), 100.0, 102.0, 99.0, 101.0, 10.0)
        for index in range(30)
    )
    return MarketSnapshot(
        source="hyperliquid",
        instrument="BTC-USDC-PERP",
        received_at=candles[-1].timestamp + timedelta(minutes=1),
        mid_price=101.0,
        candles=candles,
    )


def indicator_set(direction: str = "LONG") -> IndicatorSet:
    bullish = direction == "LONG"
    fast, slow = (102.0, 100.0) if bullish else (100.0, 102.0)
    rsi = 60.0 if bullish else 40.0
    imbalance = 0.20 if bullish else -0.20
    regime: MarketRegime = "TRENDING_UP" if bullish else "TRENDING_DOWN"
    return IndicatorSet(
        ema_fast=fast,
        ema_slow=slow,
        rsi=rsi,
        atr=1.0,
        volume_ratio=1.2,
        book_imbalance=imbalance,
        ema_5m_fast=fast,
        ema_5m_slow=slow,
        rsi_5m=rsi,
        ema_15m_fast=fast,
        ema_15m_slow=slow,
        rsi_15m=rsi,
        market_regime=regime,
        support=99.0,
        resistance=103.0,
        range_position=0.50,
        volatility_pct=0.01,
    )


@pytest.mark.parametrize("direction", ["LONG", "SHORT"])
def test_aligned_directional_setup_has_correct_stop_and_target_geometry(direction: str) -> None:
    signal = generate_signal(market_snapshot(), indicator_set(direction))

    assert signal.direction == direction
    assert signal.entry == 101.0
    assert signal.stop is not None
    assert signal.target_1 is not None
    assert signal.target_2 is not None
    if direction == "LONG":
        assert signal.stop < signal.entry < signal.target_1 <= signal.target_2
    else:
        assert signal.target_2 <= signal.target_1 < signal.entry < signal.stop
    assert signal.actionability == "REQUIRES_RISK_APPROVAL"


def test_missing_higher_timeframe_confirmation_withholds_trade() -> None:
    indicators = replace(indicator_set(), ema_15m_fast=None)

    signal = generate_signal(market_snapshot(), indicators)

    assert signal.direction == "NO_TRADE"
    assert signal.entry is None
    assert signal.stop is None
    assert signal.actionability == "NO_TRADE"


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("atr", 0.0, "ATR"),
        ("rsi", float("nan"), "non-finite"),
        ("book_imbalance", 1.1, "imbalance"),
        ("range_position", 1.2, "Range position"),
        ("support", 101.0, "bracket"),
    ],
)
def test_invalid_feature_values_fail_closed(field: str, value: float, message: str) -> None:
    indicators = replace(indicator_set(), **cast(Any, {field: value}))

    with pytest.raises(ValueError, match=message):
        generate_signal(market_snapshot(), indicators)


def test_non_finite_higher_timeframe_feature_is_rejected() -> None:
    indicators = replace(indicator_set(), rsi_5m=float("inf"))

    with pytest.raises(ValueError, match="Optional signal features"):
        generate_signal(market_snapshot(), indicators)


def test_heuristic_score_never_exceeds_its_displayed_scale() -> None:
    indicators = replace(indicator_set(), volume_ratio=2.0)

    signal = generate_signal(market_snapshot(), indicators)

    assert signal.quality_score == 100
    assert 0 <= signal.quality_score <= 100


def test_low_relative_volume_vetoes_an_otherwise_aligned_setup() -> None:
    indicators = replace(indicator_set(), volume_ratio=0.79)

    signal = generate_signal(market_snapshot(), indicators)

    assert signal.direction == "NO_TRADE"
    assert signal.entry is None
    assert any(
        "Volume is below 80%" in reason and "withheld" in reason for reason in signal.rationale
    )


def test_non_positive_ema_feature_is_rejected() -> None:
    indicators = replace(indicator_set(), ema_5m_fast=0.0)

    with pytest.raises(ValueError, match="EMA features"):
        generate_signal(market_snapshot(), indicators)
