from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.backtesting import (
    BacktestTrade,
    ExecutionCostModel,
    evaluate_signal_path,
    replay_signal_series,
    summarize_sequential_trades,
)
from nexus.domain.market_data import Candle
from nexus.domain.signals import TradingSignal


def signal(direction: str = "LONG") -> TradingSignal:
    timestamp = datetime(2026, 1, 1, tzinfo=UTC)
    long_side = direction == "LONG"
    return TradingSignal(
        instrument="BTC-USDC-PERP",
        source="hyperliquid",
        direction=direction,  # type: ignore[arg-type]
        generated_at=timestamp + timedelta(minutes=1),
        based_on_candle_at=timestamp,
        observed_price=100.0,
        entry=100.0,
        stop=98.0 if long_side else 102.0,
        target_1=103.0 if long_side else 97.0,
        target_2=106.0 if long_side else 94.0,
        rationale=("test fixture",),
        quality_score=50,
        expires_at=timestamp + timedelta(minutes=5),
        invalidation="test",
        actionability="REQUIRES_RISK_APPROVAL",
        market_regime="TRENDING_UP" if long_side else "TRENDING_DOWN",
        support=97.0,
        resistance=103.0,
        range_position=0.5,
        volatility_pct=0.01,
    )


def candle(minute: int, open_: float, high: float, low: float, close: float) -> Candle:
    return Candle(
        datetime(2026, 1, 1, tzinfo=UTC) + timedelta(minutes=minute),
        open_,
        high,
        low,
        close,
        10.0,
    )


ZERO_COST = ExecutionCostModel(0.0, 0.0, 0.0)


def test_entry_uses_next_candle_open_and_target_exit_is_net_of_costs() -> None:
    costs = ExecutionCostModel(2.0, 1.0, 1.5, funding_bps_long=0.5)
    result = evaluate_signal_path(
        signal(),
        (candle(1, 100.5, 104.0, 100.0, 103.0),),
        costs,
    )

    assert result is not None
    assert result.entry_price == 100.5
    assert result.exit_price == 103.0
    assert result.exit_reason == "TARGET_1"
    assert result.gross_return_bps == pytest.approx((103.0 / 100.5 - 1) * 10_000)
    assert result.execution_cost_bps == pytest.approx(8.0)
    assert result.funding_cost_bps == pytest.approx(0.5)
    assert result.net_return_bps == pytest.approx(result.gross_return_bps - 8.5)


def test_stop_wins_when_stop_and_target_are_both_inside_same_candle() -> None:
    result = evaluate_signal_path(
        signal(),
        (candle(1, 100.0, 104.0, 97.0, 101.0),),
        ZERO_COST,
    )

    assert result is not None
    assert result.exit_reason == "STOP"
    assert result.exit_price == 98.0
    assert result.net_return_bps == pytest.approx(-200.0)


def test_short_trade_uses_directional_pnl_and_funding_sign() -> None:
    result = evaluate_signal_path(
        signal("SHORT"),
        (candle(1, 100.0, 100.5, 96.0, 97.0),),
        ExecutionCostModel(0.0, 0.0, 0.0, funding_bps_long=2.0),
    )

    assert result is not None
    assert result.exit_reason == "TARGET_1"
    assert result.gross_return_bps == pytest.approx(300.0)
    assert result.funding_cost_bps == pytest.approx(-2.0)
    assert result.net_return_bps == pytest.approx(302.0)


def test_signal_without_post_decision_candle_is_not_evaluated() -> None:
    assert evaluate_signal_path(signal(), (), ZERO_COST) is None


def test_same_timestamp_candle_is_rejected_to_prevent_lookahead() -> None:
    with pytest.raises(ValueError, match="strictly after"):
        evaluate_signal_path(signal(), (candle(0, 100.0, 101.0, 99.0, 100.0),), ZERO_COST)


def test_unsorted_future_candles_are_rejected() -> None:
    with pytest.raises(ValueError, match="chronological"):
        evaluate_signal_path(
            signal(),
            (
                candle(2, 100.0, 101.0, 99.0, 100.0),
                candle(1, 100.0, 101.0, 99.0, 100.0),
            ),
            ZERO_COST,
        )


def test_backtest_rejects_missing_first_post_decision_candle() -> None:
    with pytest.raises(ValueError, match="missing first post-decision"):
        evaluate_signal_path(signal(), (candle(2, 100.0, 101.0, 99.0, 100.0),), ZERO_COST)


def test_backtest_rejects_internal_one_minute_history_gap() -> None:
    with pytest.raises(ValueError, match="missing one-minute candle"):
        evaluate_signal_path(
            signal(),
            (
                candle(1, 100.0, 101.0, 99.0, 100.0),
                candle(3, 100.0, 101.0, 99.0, 100.0),
            ),
            ZERO_COST,
        )


def test_invalid_execution_costs_are_rejected() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        evaluate_signal_path(
            signal(),
            (candle(1, 100.0, 101.0, 99.0, 100.0),),
            ExecutionCostModel(-1.0, 0.0, 0.0),
        )


def test_signal_expiry_exits_at_first_open_on_expiry_boundary() -> None:
    result = evaluate_signal_path(
        signal(),
        (
            candle(1, 100.0, 101.0, 99.0, 100.5),
            candle(2, 100.5, 101.0, 100.0, 100.8),
            candle(3, 100.8, 101.5, 100.2, 101.0),
            candle(4, 101.0, 102.0, 100.5, 101.5),
            candle(5, 105.0, 106.0, 104.0, 105.5),
            candle(6, 105.0, 106.0, 104.0, 105.5),
        ),
        ZERO_COST,
    )

    assert result is not None
    assert result.exit_reason == "EXPIRY"
    assert result.exit_time == datetime(2026, 1, 1, 0, 5, tzinfo=UTC)
    assert result.exit_price == 105.0


def test_truncated_backtest_path_is_not_mislabelled_as_expiry() -> None:
    with pytest.raises(ValueError, match="does not contain the signal expiry candle"):
        evaluate_signal_path(
            signal(),
            (candle(1, 100.0, 101.0, 99.0, 100.5),),
            ZERO_COST,
        )


def trade(minute: int, net_bps: float, duration: int = 1) -> BacktestTrade:
    start = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(minutes=minute)
    return BacktestTrade(
        direction="LONG",
        entry_time=start,
        exit_time=start + timedelta(minutes=duration),
        entry_price=100.0,
        exit_price=100.0,
        exit_reason="TEST",
        gross_return_bps=net_bps,
        execution_cost_bps=0.0,
        funding_cost_bps=0.0,
        net_return_bps=net_bps,
    )


def test_summary_reports_net_expectancy_profit_factor_and_drawdown() -> None:
    summary = summarize_sequential_trades(
        (trade(0, 100.0), trade(2, -50.0), trade(4, 25.0), trade(6, 0.0))
    )

    assert summary.trade_count == 4
    assert summary.wins == 2
    assert summary.losses == 1
    assert summary.breakeven == 1
    assert summary.win_rate_pct == pytest.approx(50.0)
    assert summary.expectancy_bps == pytest.approx(18.75)
    assert summary.profit_factor == pytest.approx(2.5)
    assert summary.max_drawdown_bps == pytest.approx(50.0)


def test_summary_marks_profit_factor_undefined_without_losses() -> None:
    summary = summarize_sequential_trades((trade(0, 20.0), trade(2, 10.0)))

    assert summary.profit_factor is None


def test_summary_rejects_overlapping_trades() -> None:
    with pytest.raises(ValueError, match="Overlapping"):
        summarize_sequential_trades((trade(0, 10.0, duration=3), trade(2, -5.0)))


def test_summary_rejects_out_of_order_trade_sequence() -> None:
    with pytest.raises(ValueError, match="entry-time order"):
        summarize_sequential_trades((trade(2, -5.0), trade(0, 10.0)))


def test_replay_factory_receives_only_history_available_at_decision_time() -> None:
    candles = tuple(candle(minute, 100.0, 101.0, 99.0, 100.0) for minute in range(7))
    observed_history_lengths: list[int] = []

    def factory(history: tuple[Candle, ...]) -> TradingSignal | None:
        observed_history_lengths.append(len(history))
        return None

    results = replay_signal_series(candles, factory, ZERO_COST)

    assert observed_history_lengths == [1, 2, 3, 4, 5, 6]
    assert results == ()

    def one_signal(history: tuple[Candle, ...]) -> TradingSignal | None:
        return signal() if len(history) == 1 else None

    executed = replay_signal_series(candles, one_signal, ZERO_COST)
    assert len(executed) == 1
    assert executed[0].entry_time == candles[1].timestamp


def test_replay_rejects_signal_timestamp_not_matching_decision_candle() -> None:
    candles = tuple(candle(minute, 100.0, 101.0, 99.0, 100.0) for minute in range(3))

    def factory(history: tuple[Candle, ...]) -> TradingSignal | None:
        return signal() if len(history) == 2 else None

    with pytest.raises(ValueError, match="decision timestamp"):
        replay_signal_series(candles, factory, ZERO_COST)


def test_replay_rejects_missing_one_minute_candle_even_without_signals() -> None:
    with pytest.raises(ValueError, match="missing one-minute candle"):
        replay_signal_series(
            (
                candle(0, 100.0, 101.0, 99.0, 100.0),
                candle(2, 100.0, 101.0, 99.0, 100.0),
            ),
            lambda _: None,
            ZERO_COST,
        )


def test_replay_rejects_duplicate_or_non_monotonic_candle_timestamps() -> None:
    duplicate = candle(0, 100.0, 101.0, 99.0, 100.0)
    with pytest.raises(ValueError, match="strictly increasing"):
        replay_signal_series((duplicate, duplicate), lambda _: None, ZERO_COST)


def test_long_entry_is_skipped_when_next_open_has_already_crossed_target() -> None:
    result = evaluate_signal_path(
        signal(),
        (candle(1, 104.0, 105.0, 103.5, 104.5),),
        ZERO_COST,
    )
    assert result is None


def test_short_entry_is_skipped_when_next_open_has_already_crossed_target() -> None:
    result = evaluate_signal_path(
        signal("SHORT"),
        (candle(1, 96.0, 96.5, 95.0, 95.5),),
        ZERO_COST,
    )
    assert result is None


def test_long_entry_is_skipped_when_next_open_is_below_stop() -> None:
    result = evaluate_signal_path(
        signal(),
        (candle(1, 97.0, 98.0, 96.0, 97.5),),
        ZERO_COST,
    )
    assert result is None


def test_short_entry_is_skipped_when_next_open_is_above_stop() -> None:
    result = evaluate_signal_path(
        signal("SHORT"),
        (candle(1, 103.0, 104.0, 102.0, 103.5),),
        ZERO_COST,
    )
    assert result is None


def test_delayed_signal_skips_partially_elapsed_candle_before_entry() -> None:
    delayed = replace(signal(), generated_at=datetime(2026, 1, 1, 0, 1, 30, tzinfo=UTC))
    result = evaluate_signal_path(
        delayed,
        (
            candle(1, 100.0, 104.0, 97.0, 101.0),
            candle(2, 100.0, 104.0, 99.0, 103.0),
            candle(3, 103.0, 103.5, 102.0, 103.0),
            candle(4, 103.0, 103.5, 102.0, 103.0),
            candle(5, 103.0, 103.5, 102.0, 103.0),
        ),
        ZERO_COST,
    )

    assert result is not None
    assert result.entry_time == candle(2, 100.0, 104.0, 99.0, 103.0).timestamp
    assert result.entry_price == 100.0
    assert result.exit_reason == "TARGET_1"


def test_delayed_signal_without_a_later_full_candle_is_not_filled() -> None:
    delayed = replace(signal(), generated_at=datetime(2026, 1, 1, 0, 1, 30, tzinfo=UTC))
    assert (
        evaluate_signal_path(
            delayed,
            (candle(1, 100.0, 104.0, 97.0, 101.0),),
            ZERO_COST,
        )
        is None
    )


def test_backtest_rejects_naive_signal_generation_timestamp() -> None:
    invalid = replace(signal(), generated_at=datetime(2026, 1, 1, 0, 1))
    with pytest.raises(ValueError, match="timezone-aware"):
        evaluate_signal_path(
            invalid,
            (candle(1, 100.0, 101.0, 99.0, 100.0),),
            ZERO_COST,
        )


def test_backtest_rejects_signal_generated_before_decision_boundary() -> None:
    invalid = replace(signal(), generated_at=datetime(2026, 1, 1, 0, 0, 59, tzinfo=UTC))
    with pytest.raises(ValueError, match="cannot precede"):
        evaluate_signal_path(
            invalid,
            (candle(1, 100.0, 101.0, 99.0, 100.0),),
            ZERO_COST,
        )
