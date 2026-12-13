from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from math import isfinite
from typing import Any
from typing import Literal

from nexus.domain.market_data import INSTRUMENT, Source

FundingPriceBasis = Literal["oracle", "mark"]
PositionDirection = Literal["LONG", "SHORT"]


@dataclass(frozen=True, slots=True)
class FundingEvent:
    """One venue-specific funding event; price may be absent if source lacks it."""

    source: Source
    instrument: str
    timestamp: datetime
    funding_rate: float
    reference_price: float | None
    price_basis: FundingPriceBasis | None
    retrieved_at: datetime
    rate_type: str | None = None
    raw_payload: dict[str, Any] | None = None

    def validate(self) -> None:
        if self.source not in ("hyperliquid", "binance"):
            raise ValueError("Unexpected funding venue")
        if self.instrument != INSTRUMENT:
            raise ValueError("Unexpected funding instrument")
        if self.timestamp.tzinfo is None or self.retrieved_at.tzinfo is None:
            raise ValueError("Funding timestamps must be timezone-aware")
        if not isfinite(self.funding_rate):
            raise ValueError("Funding rate must be finite")
        if self.reference_price is None:
            if self.price_basis is not None:
                raise ValueError("Funding price basis cannot exist without a reference price")
            return
        if not isfinite(self.reference_price) or self.reference_price <= 0:
            raise ValueError("Funding reference price must be finite and positive")
        expected_basis: FundingPriceBasis = (
            "oracle" if self.source == "hyperliquid" else "mark"
        )
        if self.price_basis != expected_basis:
            raise ValueError(
                f"{self.source} funding requires {expected_basis} price basis"
            )


def funding_event_applies(
    event_at: datetime,
    *,
    position_opened_at: datetime,
    position_closed_at: datetime,
) -> bool:
    """Use strict interior boundaries; exact-time entry/exit is ambiguous and excluded."""
    if (
        event_at.tzinfo is None
        or position_opened_at.tzinfo is None
        or position_closed_at.tzinfo is None
    ):
        raise ValueError("Funding and position timestamps must be timezone-aware")
    if position_opened_at >= position_closed_at:
        raise ValueError("Position close must follow its open")
    return position_opened_at < event_at < position_closed_at


def funding_amount_paid(
    event: FundingEvent,
    *,
    direction: PositionDirection,
    quantity: float,
) -> float:
    """Return signed quote-currency cash paid: positive=paid, negative=received."""
    event.validate()
    if event.reference_price is None:
        raise ValueError("Exact funding cashflow requires the venue-correct event price")
    if not isfinite(quantity) or quantity <= 0:
        raise ValueError("Position quantity must be finite and positive")
    if direction not in ("LONG", "SHORT"):
        raise ValueError("Position direction must be LONG or SHORT")
    side_sign = 1.0 if direction == "LONG" else -1.0
    return side_sign * quantity * event.reference_price * event.funding_rate


def position_funding_cashflow_paid(
    events: tuple[FundingEvent, ...],
    *,
    source: Source,
    instrument: str,
    direction: PositionDirection,
    quantity: float,
    position_opened_at: datetime,
    position_closed_at: datetime,
) -> float:
    """Sum exact funding paid across events strictly inside one position's lifetime."""
    total = 0.0
    previous_at: datetime | None = None
    for event in events:
        event.validate()
        if event.source != source or event.instrument != instrument:
            raise ValueError("Funding event venue/instrument does not match position")
        if previous_at is not None and event.timestamp <= previous_at:
            raise ValueError("Funding events must be strictly chronological")
        previous_at = event.timestamp
        if funding_event_applies(
            event.timestamp,
            position_opened_at=position_opened_at,
            position_closed_at=position_closed_at,
        ):
            total += funding_amount_paid(event, direction=direction, quantity=quantity)
    return total
