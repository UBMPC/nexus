from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from nexus.domain.market_data import Candle
from nexus.domain.signals import TradingSignal

PaperTradeStatus = Literal["OPEN", "SUSPENDED", "CLOSED"]


@dataclass(frozen=True, slots=True)
class PaperExit:
    price: float
    reason: Literal["STOP_LOSS", "TAKE_PROFIT_1"]


def resolve_paper_exit(
    direction: str, candle: Candle, stop: float, target: float
) -> PaperExit | None:
    """Resolve completed-candle exits conservatively; stop wins ambiguous bars."""
    if direction == "LONG":
        stop_hit = candle.low <= stop
        target_hit = candle.high >= target
    elif direction == "SHORT":
        stop_hit = candle.high >= stop
        target_hit = candle.low <= target
    else:
        raise ValueError("Paper trade direction must be LONG or SHORT")
    if stop_hit:
        return PaperExit(stop, "STOP_LOSS")
    if target_hit:
        return PaperExit(target, "TAKE_PROFIT_1")
    return None


def gross_pnl(direction: str, entry: float, exit_price: float, quantity: float) -> float:
    if direction == "LONG":
        return (exit_price - entry) * quantity
    if direction == "SHORT":
        return (entry - exit_price) * quantity
    raise ValueError("Paper trade direction must be LONG or SHORT")


def eligible_for_paper_trade(signal: TradingSignal, approved: bool, quantity: float | None) -> bool:
    return bool(
        approved
        and quantity is not None
        and quantity > 0
        and signal.status == "ACTIVE"
        and signal.direction in ("LONG", "SHORT")
        and signal.entry is not None
        and signal.stop is not None
        and signal.target_1 is not None
        and signal.stop > 0
        and signal.target_1 > 0
    )
