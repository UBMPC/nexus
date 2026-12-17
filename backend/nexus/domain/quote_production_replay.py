from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from itertools import pairwise
from math import isfinite

from nexus.domain.backtesting import (
    ExecutionCostModel,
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
from nexus.domain.production_replay import (
    MIN_PRODUCTION_HISTORY_CANDLES,
    HistoricalOrderBookSnapshot,
    ProductionReplayResult,
)
from nexus.domain.quote_execution import HistoricalQuote
from nexus.domain.quote_replay import evaluate_quote_signal_path
from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import generate_signal


def replay_production_quote_signal_series(
    candles: tuple[Candle, ...],
    quotes: tuple[HistoricalQuote, ...],
    *,
    source: Source,
    risk_config: RiskConfig,
    costs: ExecutionCostModel,
    order_latency: timedelta,
    max_quote_age: timedelta,
    max_book_age_seconds: float = 10.0,
) -> ProductionReplayResult:
    """Replay real BTC signals and risk decisions against same-venue quote history.

    Signal generation uses the latest fresh quote available at each completed candle
    boundary. Approved signals are then evaluated against the causal quote path with
    explicit latency, fees and slippage. Static funding assumptions are rejected:
    event-specific venue funding must be integrated before it can enter PnL.
    """
    costs.validate()
    if costs.funding_bps_long != 0:
        raise ValueError(
            "Quote replay requires event-specific funding; static funding bps are unsupported"
        )
    if order_latency < timedelta(0):
        raise ValueError("Order latency cannot be negative")
    if max_quote_age <= timedelta(0):
        raise ValueError("Maximum quote age must be positive")
    if not isfinite(max_book_age_seconds) or max_book_age_seconds <= 0:
        raise ValueError("Maximum order-book age must be finite and positive")
    if any(candle.timestamp.tzinfo is None for candle in candles):
        raise ValueError("Historical candle timestamps must be timezone-aware")
    for candle in candles:
        candle.validate()
    if any(
        current.timestamp <= previous.timestamp for previous, current in pairwise(candles)
    ):
        raise ValueError("Historical candles must be strictly increasing")
    if any(
        (current.timestamp - previous.timestamp).total_seconds() != 60
        for previous, current in pairwise(candles)
    ):
        raise ValueError("Historical candle series contains a missing one-minute candle")

    order_books: list[HistoricalOrderBookSnapshot] = []
    for quote in quotes:
        quote.validate()
        if quote.source != source:
            raise ValueError("Historical quote venue does not match requested replay venue")
        if order_books and quote.observed_at <= order_books[-1].timestamp:
            raise ValueError("Historical quote timestamps must be strictly increasing")
        order_books.append(
            HistoricalOrderBookSnapshot(
                source=quote.source,
                timestamp=quote.observed_at,
                best_bid=quote.best_bid,
                best_ask=quote.best_ask,
                bid_depth=quote.bid_depth,
                ask_depth=quote.ask_depth,
            )
        )

    trades = []
    portfolio_inputs: list[PortfolioTradeInput] = []
    initial_equity = risk_config.configured_capital
    portfolio_equity = initial_equity
    decisions = decisions_with_book = missing_book = 0
    no_trade = risk_rejected = risk_approved = 0
    suppressed_while_open = entry_skipped = censored = 0
    book_index = -1
    last_exit_time = None

    for index in range(MIN_PRODUCTION_HISTORY_CANDLES - 1, len(candles) - 1):
        history = candles[: index + 1]
        decision_candle = history[-1]
        decision_at = decision_candle.timestamp + timedelta(minutes=1)
        if last_exit_time is not None and decision_at <= last_exit_time:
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
        age = (decision_at - book.timestamp).total_seconds()
        if age < 0 or age > max_book_age_seconds:
            missing_book += 1
            continue
        decisions_with_book += 1

        snapshot = MarketSnapshot(
            source=source,
            instrument=INSTRUMENT,
            received_at=decision_at,
            mid_price=(book.best_bid + book.best_ask) / 2.0,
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
            trade = evaluate_quote_signal_path(
                signal,
                quotes,
                costs,
                order_latency=order_latency,
                max_quote_age=max_quote_age,
            )
        except ValueError as exc:
            if any(
                marker in str(exc)
                for marker in ("No causal quote", "is stale", "No post-entry quote")
            ):
                censored += 1
                continue
            raise
        if trade is None:
            entry_skipped += 1
            continue
        if signal.stop is None:
            raise ValueError("Risk-approved production signal has no stop price")
        trades.append(trade)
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

    if (
        initial_equity is None
        or risk_config.risk_fraction is None
        or risk_config.max_notional_fraction is None
    ):
        portfolio_rows: tuple[PortfolioTrade, ...] = ()
        portfolio_summary = PortfolioSummary(0.0, 0.0, 0.0, 0, 0, 0, 0.0, False)
    else:
        portfolio_rows, portfolio_summary = simulate_sequential_portfolio(
            tuple(portfolio_inputs),
            initial_equity=initial_equity,
            risk_fraction=risk_config.risk_fraction,
            max_notional_fraction=risk_config.max_notional_fraction,
        )

    trade_rows = tuple(trades)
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
        trades=trade_rows,
        summary=summarize_sequential_trades(trade_rows),
        portfolio_trades=portfolio_rows,
        portfolio_summary=portfolio_summary,
    )
