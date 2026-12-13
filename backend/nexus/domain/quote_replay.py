from __future__ import annotations

from datetime import timedelta
from math import isfinite
from typing import cast

from nexus.domain.backtesting import BacktestTrade, ExecutionCostModel
from nexus.domain.market_data import Source
from nexus.domain.quote_execution import (
    HistoricalQuote,
    executable_quote_price,
    select_causal_quote,
)
from nexus.domain.signals import TradingSignal


def evaluate_quote_signal_path(
    signal: TradingSignal,
    quotes: tuple[HistoricalQuote, ...],
    costs: ExecutionCostModel,
    *,
    order_latency: timedelta,
    max_quote_age: timedelta,
) -> BacktestTrade | None:
    """Evaluate a signal against timestamped executable bid/ask observations.

    The entry uses the latest same-venue quote available at simulated order arrival.
    Subsequent quotes trigger stop/target exits using the executable side of the book.
    If neither is touched, a fresh causal quote at expiry supplies the exit. Observed
    bid/ask already includes spread, so a separate spread assumption is rejected.
    This is top-of-book simulation: it does not model queue position or depth impact.
    """
    costs.validate()
    if costs.spread_bps_round_trip != 0:
        raise ValueError("Quote replay includes observed spread; separate spread cost must be zero")
    if order_latency < timedelta(0):
        raise ValueError("Order latency cannot be negative")
    if max_quote_age <= timedelta(0):
        raise ValueError("Maximum quote age must be positive")
    if signal.source not in ("hyperliquid", "binance"):
        raise ValueError("Unsupported quote replay venue")
    if signal.direction not in ("LONG", "SHORT"):
        return None
    source = cast(Source, signal.source)
    if signal.entry is None or signal.stop is None or signal.target_1 is None:
        raise ValueError("Directional signal is missing entry, stop or target")
    if any(
        timestamp.tzinfo is None
        for timestamp in (signal.generated_at, signal.based_on_candle_at, signal.expires_at)
    ):
        raise ValueError("Signal timestamps must be timezone-aware")
    if signal.generated_at < signal.based_on_candle_at + timedelta(minutes=1):
        raise ValueError("Signal generation precedes the completed decision candle")
    if not all(
        isfinite(value) and value > 0 for value in (signal.entry, signal.stop, signal.target_1)
    ):
        raise ValueError("Signal price levels must be finite and positive")
    if signal.direction == "LONG" and not signal.stop < signal.entry < signal.target_1:
        raise ValueError("Long signal stop/entry/target geometry is invalid")
    if signal.direction == "SHORT" and not signal.target_1 < signal.entry < signal.stop:
        raise ValueError("Short signal stop/entry/target geometry is invalid")

    previous = None
    for quote in quotes:
        quote.validate()
        if quote.source != signal.source:
            raise ValueError("Quote venue does not match signal venue")
        if previous is not None and quote.observed_at <= previous:
            raise ValueError("Quote timestamps must be strictly increasing")
        previous = quote.observed_at

    order_arrival_at = signal.generated_at + order_latency
    if order_arrival_at >= signal.expires_at:
        return None
    entry_quote = select_causal_quote(
        quotes,
        source=source,
        order_arrival_at=order_arrival_at,
        max_age=max_quote_age,
    )
    raw_entry = executable_quote_price(entry_quote, direction=signal.direction, action="ENTRY")
    slippage = costs.slippage_bps_per_side / 10_000.0
    entry_price = raw_entry * (1.0 + slippage if signal.direction == "LONG" else 1.0 - slippage)
    if signal.direction == "LONG":
        if entry_price <= signal.stop or entry_price >= signal.target_1:
            return None
    elif entry_price >= signal.stop or entry_price <= signal.target_1:
        return None

    exit_price = None
    exit_time = None
    exit_reason = None
    for quote in quotes:
        if quote.observed_at <= order_arrival_at or quote.observed_at > signal.expires_at:
            continue
        raw_exit = executable_quote_price(quote, direction=signal.direction, action="EXIT")
        if signal.direction == "LONG":
            if raw_exit <= signal.stop:
                exit_reason = "STOP"
            elif raw_exit >= signal.target_1:
                exit_reason = "TARGET_1"
        else:
            if raw_exit >= signal.stop:
                exit_reason = "STOP"
            elif raw_exit <= signal.target_1:
                exit_reason = "TARGET_1"
        if exit_reason is not None:
            exit_arrival_at = quote.observed_at + order_latency
            fill_quote = select_causal_quote(
                quotes,
                source=signal.source,
                order_arrival_at=exit_arrival_at,
                max_age=max_quote_age,
            )
            raw_fill = executable_quote_price(fill_quote, direction=signal.direction, action="EXIT")
            exit_price = raw_fill * (
                1.0 - slippage if signal.direction == "LONG" else 1.0 + slippage
            )
            exit_time = exit_arrival_at
            break

    if exit_price is None:
        expiry_arrival_at = signal.expires_at + order_latency
        expiry_quote = select_causal_quote(
            quotes,
            source=signal.source,
            order_arrival_at=expiry_arrival_at,
            max_age=max_quote_age,
        )
        if expiry_quote.observed_at <= order_arrival_at:
            raise ValueError("No post-entry quote exists before signal expiry")
        raw_exit = executable_quote_price(expiry_quote, direction=signal.direction, action="EXIT")
        exit_price = raw_exit * (1.0 - slippage if signal.direction == "LONG" else 1.0 + slippage)
        exit_time = expiry_arrival_at
        exit_reason = "EXPIRY"

    sign = 1.0 if signal.direction == "LONG" else -1.0
    gross_bps = sign * (exit_price / entry_price - 1.0) * 10_000.0
    execution_bps = 2.0 * costs.fee_bps_per_side + 2.0 * costs.slippage_bps_per_side
    funding_bps = costs.funding_bps_long if signal.direction == "LONG" else -costs.funding_bps_long
    if exit_time is None or exit_reason is None:
        raise RuntimeError("Quote replay exit state was not resolved")

    return BacktestTrade(
        direction=signal.direction,
        entry_time=order_arrival_at,
        exit_time=exit_time,
        entry_price=entry_price,
        exit_price=exit_price,
        exit_reason=exit_reason,
        gross_return_bps=gross_bps,
        execution_cost_bps=execution_bps,
        funding_cost_bps=funding_bps,
        net_return_bps=gross_bps - execution_bps - funding_bps,
    )
