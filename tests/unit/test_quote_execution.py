from datetime import UTC, datetime, timedelta

import pytest
from typing import cast

from nexus.domain.quote_execution import (
    HistoricalQuote,
    OrderAction,
    TradeDirection,
    executable_quote_price,
    select_causal_quote,
)

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def quote(seconds: int, *, source: str = "hyperliquid") -> HistoricalQuote:
    return HistoricalQuote(
        source=source,  # type: ignore[arg-type]
        observed_at=T0 + timedelta(seconds=seconds),
        best_bid=99.0 + seconds,
        best_ask=101.0 + seconds,
        bid_size=2.0,
        ask_size=3.0,
    )


def test_quote_selection_uses_latest_observation_not_after_arrival() -> None:
    selected = select_causal_quote(
        (quote(1), quote(3), quote(5)),
        source="hyperliquid",
        order_arrival_at=T0 + timedelta(seconds=4),
        max_age=timedelta(seconds=2),
    )
    assert selected == quote(3)


def test_quote_selection_rejects_future_only_or_stale_quotes() -> None:
    with pytest.raises(ValueError, match="No causal quote"):
        select_causal_quote(
            (quote(5),),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=4),
            max_age=timedelta(seconds=2),
        )
    with pytest.raises(ValueError, match="stale"):
        select_causal_quote(
            (quote(1),),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=4),
            max_age=timedelta(seconds=2),
        )


def test_quote_selection_rejects_cross_venue_and_non_monotonic_history() -> None:
    with pytest.raises(ValueError, match="venue"):
        select_causal_quote(
            (quote(1, source="binance"),),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=2),
            max_age=timedelta(seconds=2),
        )
    with pytest.raises(ValueError, match="strictly increasing"):
        select_causal_quote(
            (quote(2), quote(1)),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=3),
            max_age=timedelta(seconds=3),
        )


@pytest.mark.parametrize(
    ("direction", "action", "expected"),
    [
        ("LONG", "ENTRY", 101.0),
        ("LONG", "EXIT", 99.0),
        ("SHORT", "ENTRY", 99.0),
        ("SHORT", "EXIT", 101.0),
    ],
)
def test_executable_quote_price_uses_correct_bid_ask_side(
    direction: TradeDirection, action: OrderAction, expected: float
) -> None:
    assert (
        executable_quote_price(
            quote(0),
            direction=direction,
            action=action,  # type: ignore[arg-type]
        )
        == expected
    )


def test_quote_selection_validates_entire_history_after_arrival_boundary() -> None:
    with pytest.raises(ValueError, match="venue"):
        select_causal_quote(
            (quote(1), quote(5, source="binance"), quote(6)),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=3),
            max_age=timedelta(seconds=3),
        )


def test_executable_quote_price_rejects_unknown_action_or_direction() -> None:
    with pytest.raises(ValueError, match="order action"):
        executable_quote_price(
            quote(0),
            direction="LONG",
            action="UNKNOWN",  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="trade direction"):
        executable_quote_price(
            quote(0),
            direction=cast(TradeDirection, "SIDEWAYS"),
            action="ENTRY"
        )


def test_quote_selection_rejects_naive_arrival_and_non_positive_age() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        select_causal_quote(
            (quote(1),),
            source="hyperliquid",
            order_arrival_at=datetime(2026, 1, 1),
            max_age=timedelta(seconds=1),
        )
    with pytest.raises(ValueError, match="positive"):
        select_causal_quote(
            (quote(1),),
            source="hyperliquid",
            order_arrival_at=T0 + timedelta(seconds=2),
            max_age=timedelta(0),
        )
