from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from itertools import pairwise
from math import isfinite

from nexus.domain.backtesting import (
    BacktestSummary,
    BacktestTrade,
    ExecutionCostModel,
    evaluate_signal_path,
    summarize_sequential_trades,
)
from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot, Source
from nexus.domain.portfolio import (
    PortfolioSummary,
    PortfolioTrade,
    PortfolioTradeInput,
    simulate_sequential_portfolio,
)
from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import generate_signal

MIN_PRODUCTION_HISTORY_CANDLES = 330


@dataclass(frozen=True, slots=True)
class HistoricalOrderBookSnapshot:
    """Timestamped top-of-book and top-five depth observation from one venue."""

    source: Source
    timestamp: datetime
    best_bid: float
    best_ask: float
    bid_depth: float
    ask_depth: float

    def validate(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("Historical order-book timestamps must be timezone-aware")
        values = (self.best_bid, self.best_ask, self.bid_depth, self.ask_depth)
        if not all(isfinite(value) for value in values):
            raise ValueError("Historical order-book values must be finite")
        if self.best_bid <= 0 or self.best_ask < self.best_bid:
            raise ValueError("Historical order-book prices are invalid")
        if self.bid_depth < 0 or self.ask_depth < 0:
            raise ValueError("Historical order-book depth cannot be negative")
        if self.bid_depth + self.ask_depth <= 0:
            raise ValueError("Historical order-book depth must have positive total size")


@dataclass(frozen=True, slots=True)
class ProductionReplayResult:
    source: Source
    decisions: int
    decisions_with_book: int
    missing_book: int
    no_trade: int
    risk_rejected: int
    risk_approved: int
    suppressed_while_open: int
    entry_skipped: int
    censored: int
    trades: tuple[BacktestTrade, ...]
    summary: BacktestSummary
    portfolio_trades: tuple[PortfolioTrade, ...]
    portfolio_summary: PortfolioSummary


def replay_production_signal_series(
    candles: tuple[Candle, ...],
    order_books: tuple[HistoricalOrderBookSnapshot, ...],
    *,
    source: Source,
    risk_config: RiskConfig,
    costs: ExecutionCostModel,
    max_book_age_seconds: float = 10.0,
) -> ProductionReplayResult:
    """Replay the actual indicator, signal and risk functions using causal book data.

    Candle provenance is declared by the caller through the single-source argument.
    Every decision uses only the latest order-book observation at or before the
    completed decision candle. No cross-venue blending or synthetic book values are
    permitted. Signals without risk approval are never passed to the trade evaluator.
    """
    costs.validate()
    if not isfinite(max_book_age_seconds) or max_book_age_seconds <= 0:
        raise ValueError("Maximum historical order-book age must be finite and positive")
    if any(candle.timestamp.tzinfo is None for candle in candles):
        raise ValueError("Historical candle timestamps must be timezone-aware")
    for candle in candles:
        candle.validate()
    if any(current.timestamp <= previous.timestamp for previous, current in pairwise(candles)):
        raise ValueError("Historical candles must be strictly increasing")
    if any(
        (current.timestamp - previous.timestamp).total_seconds() != 60
        for previous, current in pairwise(candles)
    ):
        raise ValueError("Historical candle series contains a missing one-minute candle")
    for book in order_books:
        book.validate()
        if book.source != source:
            raise ValueError("Historical order-book venue does not match candle dataset venue")
    if any(current.timestamp <= previous.timestamp for previous, current in pairwise(order_books)):
        raise ValueError("Historical order-book timestamps must be strictly increasing")

    trades: list[BacktestTrade] = []
    portfolio_inputs: list[PortfolioTradeInput] = []
    portfolio_initial_equity = risk_config.configured_capital
    portfolio_equity = portfolio_initial_equity
    decisions = decisions_with_book = missing_book = 0
    no_trade = risk_rejected = risk_approved = 0
    suppressed_while_open = entry_skipped = censored = 0
    book_index = -1
    last_exit_time: datetime | None = None

    for index in range(MIN_PRODUCTION_HISTORY_CANDLES - 1, len(candles) - 1):
        history = candles[: index + 1]
        decision_candle = history[-1]
        decision_at = decision_candle.timestamp + timedelta(minutes=1)
        if last_exit_time is not None and decision_candle.timestamp <= last_exit_time:
            suppressed_while_open += 1
            continue
        decisions += 1

        while (
            book_index + 1 < len(order_books)
            and order_books[book_index + 1].timestamp <= decision_at
        ):
            book_index += 1
        if book_index < 0:
            missing_book += 1
            continue
        book = order_books[book_index]
        age = (decision_at - book.timestamp.astimezone(UTC)).total_seconds()
        if age < 0 or age > max_book_age_seconds:
            missing_book += 1
            continue
        decisions_with_book += 1

        mid_price = (book.best_bid + book.best_ask) / 2.0
        snapshot = MarketSnapshot(
            source=source,
            instrument=INSTRUMENT,
            received_at=decision_at,
            mid_price=mid_price,
            candles=history,
            best_bid=book.best_bid,
            best_ask=book.best_ask,
            bid_depth=book.bid_depth,
            ask_depth=book.ask_depth,
            book_received_at=book.timestamp,
        )
        snapshot.validate(decision_at)
        indicators = calculate_indicators(history, snapshot.book_imbalance)
        signal = generate_signal(snapshot, indicators)
        if signal.source != source or signal.based_on_candle_at != decision_candle.timestamp:
            raise ValueError("Production signal provenance does not match replay decision")
        if signal.direction == "NO_TRADE":
            no_trade += 1
            continue

        decision_risk_config = (
            replace(risk_config, configured_capital=portfolio_equity)
            if portfolio_equity is not None
            else risk_config
        )
        risk = evaluate_risk(signal, decision_risk_config)
        if not risk.approved:
            risk_rejected += 1
            continue
        risk_approved += 1

        try:
            trade = evaluate_signal_path(signal, candles[index + 1 :], costs)
        except ValueError as exc:
            if "does not contain the signal expiry candle" not in str(exc):
                raise
            censored += 1
            continue
        if trade is not None:
            trades.append(trade)
            if signal.stop is None:
                raise ValueError("Risk-approved production signal has no stop price")
            portfolio_input = PortfolioTradeInput(trade=trade, stop_price=signal.stop)
            portfolio_inputs.append(portfolio_input)
            if (
                portfolio_equity is not None
                and portfolio_equity > 0
                and risk_config.risk_fraction is not None
                and risk_config.max_notional_fraction is not None
            ):
                _, interim_summary = simulate_sequential_portfolio(
                    (portfolio_input,),
                    initial_equity=portfolio_equity,
                    risk_fraction=risk_config.risk_fraction,
                    max_notional_fraction=risk_config.max_notional_fraction,
                )
                portfolio_equity = interim_summary.final_equity
            last_exit_time = trade.exit_time
        else:
            entry_skipped += 1

    trade_tuple = tuple(trades)
    if (
        risk_config.configured_capital is None
        or risk_config.risk_fraction is None
        or risk_config.max_notional_fraction is None
    ):
        portfolio_rows: tuple[PortfolioTrade, ...] = ()
        portfolio_summary = PortfolioSummary(0.0, 0.0, 0.0, 0, 0, 0, 0.0, False)
    else:
        assert portfolio_initial_equity is not None
        assert risk_config.risk_fraction is not None
        assert risk_config.max_notional_fraction is not None
        portfolio_rows, portfolio_summary = simulate_sequential_portfolio(
            tuple(portfolio_inputs),
            initial_equity=portfolio_initial_equity,
            risk_fraction=risk_config.risk_fraction,
            max_notional_fraction=risk_config.max_notional_fraction,
        )
    return ProductionReplayResult(
        source=source,
        decisions=decisions,
        decisions_with_book=decisions_with_book,
        missing_book=missing_book,
        no_trade=no_trade,
        risk_rejected=risk_rejected,
        risk_approved=risk_approved,
        suppressed_while_open=suppressed_while_open,
        entry_skipped=entry_skipped,
        censored=censored,
        trades=trade_tuple,
        summary=summarize_sequential_trades(trade_tuple),
        portfolio_trades=portfolio_rows,
        portfolio_summary=portfolio_summary,
    )
