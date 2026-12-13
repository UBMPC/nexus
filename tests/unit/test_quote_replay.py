from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.backtesting import BacktestTrade, ExecutionCostModel
from nexus.domain.market_data import Source
from nexus.domain.quote_execution import HistoricalQuote
from nexus.domain.quote_replay import evaluate_quote_signal_path
from nexus.domain.signals import TradingSignal

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def signal(direction: str = "LONG") -> TradingSignal:
    return TradingSignal(
        instrument="BTC-USDC-PERP",
        source="hyperliquid",
        direction=direction,  # type: ignore[arg-type]
        generated_at=T0 + timedelta(seconds=10),
        based_on_candle_at=T0 - timedelta(minutes=1),
        observed_price=100.0,
        entry=101.0 if direction == "LONG" else 100.0,
        stop=99.0 if direction == "LONG" else 102.0,
        target_1=103.0 if direction == "LONG" else 98.0,
        target_2=105.0 if direction == "LONG" else 96.0,
        rationale=("quote replay test",),
        quality_score=50,
        expires_at=T0 + timedelta(seconds=60),
        invalidation="test",
        actionability="REQUIRES_RISK_APPROVAL",
        market_regime="TRENDING_UP",
        support=98.0,
        resistance=104.0,
        range_position=0.5,
        volatility_pct=0.01,
    )


def quote(
    seconds: int,
    bid: float,
    ask: float,
    *,
    source: Source = "hyperliquid",
) -> HistoricalQuote:
    return HistoricalQuote(
        source=source,
        observed_at=T0 + timedelta(seconds=seconds),
        best_bid=bid,
        best_ask=ask,
        bid_depth=2.0,
        ask_depth=2.0,
    )


def evaluate(
    direction: str,
    rows: tuple[HistoricalQuote, ...],
    *,
    costs: ExecutionCostModel | None = None,
) -> BacktestTrade | None:
    return evaluate_quote_signal_path(
        signal(direction),
        rows,
        costs or ExecutionCostModel(1.0, 0.0, 0.0),
        order_latency=timedelta(seconds=2),
        max_quote_age=timedelta(seconds=5),
    )


def test_long_entry_uses_ask_and_target_exit_uses_bid() -> None:
    trade = evaluate(
        "LONG",
        (quote(11, 100.0, 101.0), quote(20, 103.0, 103.5)),
    )
    assert trade is not None
    assert trade.entry_price == 101.0
    assert trade.exit_price == 103.0
    assert trade.exit_reason == "TARGET_1"
    assert trade.entry_time == T0 + timedelta(seconds=12)
    assert trade.exit_time == T0 + timedelta(seconds=22)


def test_short_entry_uses_bid_and_target_exit_uses_ask() -> None:
    trade = evaluate(
        "SHORT",
        (quote(11, 100.0, 101.0), quote(20, 97.5, 98.0)),
    )
    assert trade is not None
    assert trade.entry_price == 100.0
    assert trade.exit_price == 98.0
    assert trade.exit_reason == "TARGET_1"


def test_long_stop_is_triggered_by_executable_bid() -> None:
    trade = evaluate(
        "LONG",
        (quote(11, 100.0, 101.0), quote(20, 98.5, 99.0)),
    )
    assert trade is not None
    assert trade.exit_reason == "STOP"
    assert trade.exit_price == 98.5


def test_short_stop_is_triggered_by_executable_ask() -> None:
    trade = evaluate(
        "SHORT",
        (quote(11, 100.0, 101.0), quote(20, 102.0, 102.5)),
    )
    assert trade is not None
    assert trade.exit_reason == "STOP"
    assert trade.exit_price == 102.5


def test_expiry_uses_latest_fresh_quote_and_explicit_costs() -> None:
    trade = evaluate(
        "LONG",
        (quote(11, 100.0, 101.0), quote(58, 101.0, 101.5)),
        costs=ExecutionCostModel(2.0, 0.0, 1.0, 0.5),
    )
    assert trade is not None
    assert trade.exit_reason == "EXPIRY"
    assert trade.exit_time == T0 + timedelta(seconds=62)
    assert trade.entry_price == pytest.approx(101.0101)
    assert trade.exit_price == pytest.approx(100.9899)
    assert trade.execution_cost_bps == 6.0
    assert trade.funding_cost_bps == 0.5


def test_quote_replay_rejects_double_counted_spread() -> None:
    with pytest.raises(ValueError, match="spread cost must be zero"):
        evaluate(
            "LONG",
            (quote(11, 100.0, 101.0), quote(20, 103.0, 103.5)),
            costs=ExecutionCostModel(1.0, 1.0, 0.0),
        )


def test_quote_replay_rejects_cross_venue_history() -> None:
    with pytest.raises(ValueError, match="signal venue"):
        evaluate(
            "LONG",
            (quote(11, 100.0, 101.0, source="binance"),),
        )


def test_quote_replay_rejects_missing_or_stale_expiry_quote() -> None:
    with pytest.raises(ValueError, match="stale"):
        evaluate(
            "LONG",
            (quote(11, 100.0, 101.0), quote(20, 101.0, 101.5)),
        )


def test_quote_replay_never_uses_a_future_quote_for_entry() -> None:
    with pytest.raises(ValueError, match="No causal quote"):
        evaluate(
            "LONG",
            (quote(13, 100.0, 101.0), quote(20, 103.0, 103.5)),
        )


def test_quote_replay_rejects_negative_latency() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        evaluate_quote_signal_path(
            signal(),
            (quote(11, 100.0, 101.0), quote(20, 103.0, 103.5)),
            ExecutionCostModel(0.0, 0.0, 0.0),
            order_latency=timedelta(seconds=-1),
            max_quote_age=timedelta(seconds=5),
        )


def test_exit_fill_uses_quote_available_after_exit_latency() -> None:
    trade = evaluate(
        "LONG",
        (
            quote(11, 100.0, 101.0),
            quote(20, 103.0, 103.5),
            quote(21, 103.5, 104.0),
        ),
    )
    assert trade is not None
    assert trade.exit_reason == "TARGET_1"
    assert trade.exit_time == T0 + timedelta(seconds=22)
    assert trade.exit_price == 103.5
