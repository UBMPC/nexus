from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from typing import Literal

from nexus.domain.market_data import Source

TradeDirection = Literal["LONG", "SHORT"]
OrderAction = Literal["ENTRY", "EXIT"]


@dataclass(frozen=True, slots=True)
class HistoricalQuote:
    """One venue-specific top-of-book observation available at its recorded time."""

    source: Source
    observed_at: datetime
    best_bid: float
    best_ask: float
    bid_depth: float
    ask_depth: float

    def validate(self) -> None:
        if self.observed_at.tzinfo is None:
            raise ValueError("Quote timestamp must be timezone-aware")
        values = (self.best_bid, self.best_ask, self.bid_depth, self.ask_depth)
        if not all(isfinite(value) for value in values):
            raise ValueError("Quote values must be finite")
        if self.best_bid <= 0 or self.best_ask < self.best_bid:
            raise ValueError("Quote bid/ask is invalid")
        if self.bid_depth < 0 or self.ask_depth < 0:
            raise ValueError("Quote sizes cannot be negative")


def select_causal_quote(
    quotes: tuple[HistoricalQuote, ...],
    *,
    source: Source,
    order_arrival_at: datetime,
    max_age: timedelta,
) -> HistoricalQuote:
    """Select the latest same-venue quote observed no later than order arrival.

    The caller must supply a quote history whose timestamps are strictly increasing.
    Future quotes are never eligible; missing or stale observations fail closed.
    """
    if order_arrival_at.tzinfo is None:
        raise ValueError("Order-arrival timestamp must be timezone-aware")
    if max_age <= timedelta(0):
        raise ValueError("Maximum quote age must be positive")
    previous: datetime | None = None
    eligible: HistoricalQuote | None = None
    for quote in quotes:
        quote.validate()
        if quote.source != source:
            raise ValueError("Quote venue does not match the requested execution venue")
        if previous is not None and quote.observed_at <= previous:
            raise ValueError("Quote timestamps must be strictly increasing")
        previous = quote.observed_at
        if quote.observed_at <= order_arrival_at:
            eligible = quote
    if eligible is None:
        raise ValueError("No causal quote exists at or before order arrival")
    age = order_arrival_at - eligible.observed_at
    if age < timedelta(0) or age > max_age:
        raise ValueError("Latest causal quote is stale")
    return eligible


def executable_quote_price(
    quote: HistoricalQuote,
    *,
    direction: TradeDirection,
    action: OrderAction,
) -> float:
    """Return the conservative top-of-book price for a marketable order."""
    quote.validate()
    if direction not in ("LONG", "SHORT"):
        raise ValueError("Unsupported trade direction")
    if action not in ("ENTRY", "EXIT"):
        raise ValueError("Unsupported order action")
    if direction == "LONG":
        return quote.best_ask if action == "ENTRY" else quote.best_bid
    return quote.best_bid if action == "ENTRY" else quote.best_ask
