from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise
from math import isfinite

from nexus.domain.backtesting import BacktestTrade


@dataclass(frozen=True, slots=True)
class PortfolioTradeInput:
    trade: BacktestTrade
    stop_price: float


@dataclass(frozen=True, slots=True)
class PortfolioTrade:
    entry_time: datetime
    exit_time: datetime
    direction: str
    entry_price: float
    exit_price: float
    stop_price: float
    quantity: float
    notional: float
    risk_amount: float
    equity_before: float
    pnl: float
    equity_after: float
    net_return_bps: float


@dataclass(frozen=True, slots=True)
class PortfolioSummary:
    initial_equity: float
    final_equity: float
    net_return_pct: float
    trade_count: int
    winning_trades: int
    losing_trades: int
    max_drawdown_pct: float
    bankrupt: bool


def simulate_sequential_portfolio(
    trades: tuple[PortfolioTradeInput, ...],
    *,
    initial_equity: float,
    risk_fraction: float,
    max_notional_fraction: float,
) -> tuple[tuple[PortfolioTrade, ...], PortfolioSummary]:
    """Compound sequential trade PnL using actual replay fills and stop distances.

    Position quantity is recalculated from current equity at each entry. This is a
    research accounting model, not a margin/liquidation or exchange-fill simulator.
    """
    if not isfinite(initial_equity) or initial_equity <= 0:
        raise ValueError("Initial portfolio equity must be finite and positive")
    if not isfinite(risk_fraction) or not 0 < risk_fraction < 1:
        raise ValueError("Portfolio risk fraction must be between zero and one")
    if not isfinite(max_notional_fraction) or not 0 < max_notional_fraction <= 1:
        raise ValueError("Portfolio maximum notional fraction must be in (0, 1]")
    ordered = tuple(sorted(trades, key=lambda item: item.trade.entry_time))
    if ordered != trades:
        raise ValueError("Portfolio trades must be supplied in entry-time order")
    for previous, current in pairwise(ordered):
        if previous.trade.exit_time > current.trade.entry_time:
            raise ValueError("Portfolio replay does not permit overlapping positions")

    equity = initial_equity
    peak_equity = initial_equity
    max_drawdown_pct = 0.0
    rows: list[PortfolioTrade] = []
    for item in ordered:
        trade = item.trade
        if equity <= 0:
            break
        values = (item.stop_price, trade.entry_price, trade.exit_price, trade.net_return_bps)
        if not all(isfinite(value) for value in values):
            raise ValueError("Portfolio trade contains a non-finite value")
        if trade.entry_time.tzinfo is None or trade.exit_time.tzinfo is None:
            raise ValueError("Portfolio trade timestamps must be timezone-aware")
        if trade.entry_time >= trade.exit_time:
            raise ValueError("Portfolio trade exit must follow its entry")
        if trade.entry_price <= 0 or trade.exit_price <= 0 or item.stop_price <= 0:
            raise ValueError("Portfolio trade prices must be positive")
        if trade.direction == "LONG":
            valid_stop = item.stop_price < trade.entry_price
        elif trade.direction == "SHORT":
            valid_stop = item.stop_price > trade.entry_price
        else:
            raise ValueError("Portfolio trade direction must be LONG or SHORT")
        if not valid_stop:
            raise ValueError("Portfolio stop must remain beyond the actual fill price")
        stop_distance = abs(trade.entry_price - item.stop_price)
        risk_budget = equity * risk_fraction
        risk_limited_quantity = risk_budget / stop_distance
        notional_cap = equity * max_notional_fraction
        quantity = min(risk_limited_quantity, notional_cap / trade.entry_price)
        notional = quantity * trade.entry_price
        risk_amount = quantity * stop_distance
        pnl = notional * trade.net_return_bps / 10_000.0
        equity_after = equity + pnl
        rows.append(
            PortfolioTrade(
                entry_time=trade.entry_time,
                exit_time=trade.exit_time,
                direction=trade.direction,
                entry_price=trade.entry_price,
                exit_price=trade.exit_price,
                stop_price=item.stop_price,
                quantity=quantity,
                notional=notional,
                risk_amount=risk_amount,
                equity_before=equity,
                pnl=pnl,
                equity_after=equity_after,
                net_return_bps=trade.net_return_bps,
            )
        )
        equity = equity_after
        peak_equity = max(peak_equity, equity)
        if peak_equity > 0:
            max_drawdown_pct = max(
                max_drawdown_pct,
                (peak_equity - equity) / peak_equity * 100.0,
            )

    wins = sum(row.pnl > 0 for row in rows)
    losses = sum(row.pnl < 0 for row in rows)
    summary = PortfolioSummary(
        initial_equity=initial_equity,
        final_equity=equity,
        net_return_pct=(equity / initial_equity - 1.0) * 100.0,
        trade_count=len(rows),
        winning_trades=wins,
        losing_trades=losses,
        max_drawdown_pct=max_drawdown_pct,
        bankrupt=equity <= 0,
    )
    return tuple(rows), summary
