from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import pairwise
from math import isfinite

from nexus.domain.market_data import Candle
from nexus.domain.signals import TradingSignal


@dataclass(frozen=True, slots=True)
class ExecutionCostModel:
    """Explicit per-side execution assumptions; rates are expressed in basis points."""

    fee_bps_per_side: float
    spread_bps_round_trip: float
    slippage_bps_per_side: float
    funding_bps_long: float = 0.0

    def validate(self) -> None:
        values = (
            self.fee_bps_per_side,
            self.spread_bps_round_trip,
            self.slippage_bps_per_side,
            self.funding_bps_long,
        )
        if not all(isfinite(value) for value in values):
            raise ValueError("Execution costs must be finite")
        if min(values[:3]) < 0:
            raise ValueError("Fees, spread and slippage cannot be negative")


@dataclass(frozen=True, slots=True)
class BacktestTrade:
    direction: str
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    exit_reason: str
    gross_return_bps: float
    execution_cost_bps: float
    funding_cost_bps: float
    net_return_bps: float


def evaluate_signal_path(
    signal: TradingSignal,
    future_candles: tuple[Candle, ...],
    costs: ExecutionCostModel,
) -> BacktestTrade | None:
    """Evaluate one signal using only candles strictly after its decision candle.

    Entry is the next candle open, not the signal's observed close. Stop wins any
    same-candle stop/target collision. This first evaluator models a single full
    exit at the stop or target_1; it is not a portfolio or partial-fill simulator.
    """
    costs.validate()
    if signal.direction not in ("LONG", "SHORT"):
        return None
    if signal.entry is None or signal.stop is None or signal.target_1 is None:
        raise ValueError("Directional signal is missing entry, stop or target")
    if (
        signal.based_on_candle_at.tzinfo is None
        or signal.generated_at.tzinfo is None
        or signal.expires_at.tzinfo is None
    ):
        raise ValueError("Signal timestamps must be timezone-aware")
    decision_boundary = signal.based_on_candle_at + timedelta(minutes=1)
    if signal.generated_at < decision_boundary:
        raise ValueError("Signal generation cannot precede the completed decision candle")
    if not all(
        isfinite(value) and value > 0 for value in (signal.entry, signal.stop, signal.target_1)
    ):
        raise ValueError("Signal price levels must be finite and positive")
    if signal.direction == "LONG" and not signal.stop < signal.entry < signal.target_1:
        raise ValueError("Long signal stop/entry/target geometry is invalid")
    if signal.direction == "SHORT" and not signal.target_1 < signal.entry < signal.stop:
        raise ValueError("Short signal stop/entry/target geometry is invalid")

    ordered = tuple(sorted(future_candles, key=lambda candle: candle.timestamp))
    if ordered != future_candles:
        raise ValueError("Future candles must be supplied in chronological order")
    if any(candle.timestamp.tzinfo is None for candle in ordered):
        raise ValueError("Candle timestamps must be timezone-aware")
    if any(current.timestamp <= previous.timestamp for previous, current in pairwise(ordered)):
        raise ValueError("Future candle timestamps must be strictly increasing")
    for candle in ordered:
        candle.validate()
    if any(candle.timestamp <= signal.based_on_candle_at for candle in ordered):
        raise ValueError("Backtest candles must be strictly after the decision candle")
    if signal.expires_at.second != 0 or signal.expires_at.microsecond != 0:
        raise ValueError("Backtest expiry must align to a one-minute candle boundary")
    path = tuple(candle for candle in ordered if candle.timestamp <= signal.expires_at)
    if not path:
        return None
    expected_first = signal.based_on_candle_at + timedelta(minutes=1)
    if path[0].timestamp != expected_first:
        raise ValueError("Backtest path has a missing first post-decision one-minute candle")
    if any(
        (current.timestamp - previous.timestamp).total_seconds() != 60
        for previous, current in pairwise(path)
    ):
        raise ValueError("Backtest path contains a missing one-minute candle")

    # A live analysis can finish after the next minute has already opened. That
    # partially elapsed candle is not an executable next-open fill and its earlier
    # high/low must not be used to judge a position that did not yet exist.
    eligible = tuple(
        candle
        for candle in path
        if signal.generated_at <= candle.timestamp < signal.expires_at
    )
    if not eligible:
        return None
    entry_candle = eligible[0]
    entry_price = entry_candle.open
    exit_price: float | None = None
    exit_time: datetime | None = None
    reason: str | None = None
    if signal.direction == "LONG":
        if entry_price <= signal.stop:
            return None  # Setup was invalidated before a valid entry was available.
        if entry_price >= signal.target_1:
            return None  # The target was already passed before a valid entry could occur.
        for candle in eligible:
            if candle.low <= signal.stop:
                exit_price, exit_time, reason = (
                    signal.stop,
                    candle.timestamp + timedelta(minutes=1),
                    "STOP",
                )
                break
            if candle.high >= signal.target_1:
                exit_price, exit_time, reason = (
                    signal.target_1,
                    candle.timestamp + timedelta(minutes=1),
                    "TARGET_1",
                )
                break
    else:
        if entry_price >= signal.stop:
            return None  # Setup was invalidated before a valid entry was available.
        if entry_price <= signal.target_1:
            return None  # The target was already passed before a valid entry could occur.
        for candle in eligible:
            if candle.high >= signal.stop:
                exit_price, exit_time, reason = (
                    signal.stop,
                    candle.timestamp + timedelta(minutes=1),
                    "STOP",
                )
                break
            if candle.low <= signal.target_1:
                exit_price, exit_time, reason = (
                    signal.target_1,
                    candle.timestamp + timedelta(minutes=1),
                    "TARGET_1",
                )
                break
    if exit_price is None:
        expiry_candle = next(
            (candle for candle in ordered if candle.timestamp == signal.expires_at),
            None,
        )
        if expiry_candle is None:
            raise ValueError("Backtest path does not contain the signal expiry candle")
        exit_price, exit_time, reason = expiry_candle.open, expiry_candle.timestamp, "EXPIRY"

    if exit_price is None or exit_time is None or reason is None:
        raise RuntimeError("Backtest exit state was not resolved")

    sign = 1.0 if signal.direction == "LONG" else -1.0
    gross_bps = sign * (exit_price / entry_price - 1.0) * 10_000
    execution_bps = (
        2.0 * costs.fee_bps_per_side
        + costs.spread_bps_round_trip
        + 2.0 * costs.slippage_bps_per_side
    )
    funding_bps = costs.funding_bps_long if signal.direction == "LONG" else -costs.funding_bps_long
    return BacktestTrade(
        direction=signal.direction,
        entry_time=entry_candle.timestamp,
        exit_time=exit_time,
        entry_price=entry_price,
        exit_price=exit_price,
        exit_reason=reason,
        gross_return_bps=gross_bps,
        execution_cost_bps=execution_bps,
        funding_cost_bps=funding_bps,
        net_return_bps=gross_bps - execution_bps - funding_bps,
    )


@dataclass(frozen=True, slots=True)
class BacktestSummary:
    trade_count: int
    wins: int
    losses: int
    breakeven: int
    win_rate_pct: float
    expectancy_bps: float
    profit_factor: float | None
    max_drawdown_bps: float


def summarize_sequential_trades(trades: tuple[BacktestTrade, ...]) -> BacktestSummary:
    """Summarize a non-overlapping sequence of net trade returns, not a portfolio."""
    if not trades:
        return BacktestSummary(0, 0, 0, 0, 0.0, 0.0, None, 0.0)
    ordered = tuple(sorted(trades, key=lambda trade: trade.entry_time))
    if ordered != trades:
        raise ValueError("Backtest trades must be supplied in entry-time order")
    for previous, current in pairwise(ordered):
        if previous.exit_time > current.entry_time:
            raise ValueError("Overlapping trades require portfolio-level accounting")
    returns = tuple(trade.net_return_bps for trade in ordered)
    if not all(isfinite(value) for value in returns):
        raise ValueError("Trade returns must be finite")
    wins = sum(value > 0 for value in returns)
    losses = sum(value < 0 for value in returns)
    breakeven = len(returns) - wins - losses
    gross_profit = sum(value for value in returns if value > 0)
    gross_loss = -sum(value for value in returns if value < 0)
    equity = 0.0
    peak = 0.0
    max_drawdown = 0.0
    for value in returns:
        equity += value
        peak = max(peak, equity)
        max_drawdown = max(max_drawdown, peak - equity)
    return BacktestSummary(
        trade_count=len(returns),
        wins=wins,
        losses=losses,
        breakeven=breakeven,
        win_rate_pct=wins / len(returns) * 100.0,
        expectancy_bps=sum(returns) / len(returns),
        profit_factor=gross_profit / gross_loss if gross_loss > 0 else None,
        max_drawdown_bps=max_drawdown,
    )


def replay_signal_series(
    candles: tuple[Candle, ...],
    signal_factory: Callable[[tuple[Candle, ...]], TradingSignal | None],
    costs: ExecutionCostModel,
) -> tuple[BacktestTrade, ...]:
    """Replay a caller-supplied causal signal factory over an ordered candle series.

    The factory receives only the history available through the current decision
    candle. This function deliberately does not invent a production feature warm-up
    policy or risk configuration; callers must provide the same validated signal
    and risk policy intended for evaluation.
    """
    typed_factory = signal_factory
    if not candles:
        return ()
    for candle in candles:
        candle.validate()
    if any(current.timestamp <= previous.timestamp for previous, current in pairwise(candles)):
        raise ValueError("Replay candles must be strictly increasing")
    if any(
        (current.timestamp - previous.timestamp).total_seconds() != 60
        for previous, current in pairwise(candles)
    ):
        raise ValueError("Replay history contains a missing one-minute candle")
    results: list[BacktestTrade] = []
    for index in range(len(candles) - 1):
        history = candles[: index + 1]
        if results and history[-1].timestamp <= results[-1].exit_time:
            continue
        signal = typed_factory(history)
        if signal is None or signal.direction == "NO_TRADE":
            continue
        if signal.based_on_candle_at != history[-1].timestamp:
            raise ValueError("Signal decision timestamp must match the latest available candle")
        future = tuple(
            candle for candle in candles[index + 1 :] if candle.timestamp <= signal.expires_at
        )
        if not future:
            continue
        result = evaluate_signal_path(signal, future, costs)
        if result is not None:
            results.append(result)
    return tuple(results)
