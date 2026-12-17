from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.funding import (
    FundingEvent,
    funding_amount_paid,
    funding_event_applies,
    position_funding_cashflow_paid,
)

T0 = datetime(2026, 1, 1, tzinfo=UTC)


def event(
    source: str = "binance",
    rate: float = 0.001,
    price: float | None = 100_000.0,
    basis: str | None = "mark",
    minute: int = 1,
) -> FundingEvent:
    return FundingEvent(
        source=source,  # type: ignore[arg-type]
        instrument="BTC-USDC-PERP",
        timestamp=T0 + timedelta(minutes=minute),
        funding_rate=rate,
        reference_price=price,
        price_basis=basis,  # type: ignore[arg-type]
        retrieved_at=T0 + timedelta(days=1),
    )


def test_binance_positive_rate_means_long_pays_and_short_receives() -> None:
    row = event()
    assert funding_amount_paid(row, direction="LONG", quantity=0.2) == pytest.approx(20.0)
    assert funding_amount_paid(row, direction="SHORT", quantity=0.2) == pytest.approx(-20.0)


def test_negative_rate_reverses_cashflow_sign() -> None:
    row = event(rate=-0.001)
    assert funding_amount_paid(row, direction="LONG", quantity=0.2) == pytest.approx(-20.0)
    assert funding_amount_paid(row, direction="SHORT", quantity=0.2) == pytest.approx(20.0)


def test_hyperliquid_requires_oracle_price_not_mark_price() -> None:
    row = event(source="hyperliquid", basis="oracle")
    assert funding_amount_paid(row, direction="LONG", quantity=0.1) == pytest.approx(10.0)
    wrong_basis = event(source="hyperliquid", basis="mark")
    with pytest.raises(ValueError, match="requires oracle"):
        funding_amount_paid(wrong_basis, direction="LONG", quantity=0.1)


def test_rate_only_hyperliquid_history_cannot_claim_exact_cashflow() -> None:
    row = event(source="hyperliquid", price=None, basis=None)
    with pytest.raises(ValueError, match="requires the venue-correct"):
        funding_amount_paid(row, direction="LONG", quantity=0.1)


@pytest.mark.parametrize(
    ("event_minute", "expected"),
    [(0, False), (1, False), (2, True), (3, False), (4, False)],
)
def test_funding_requires_event_strictly_inside_position(event_minute: int, expected: bool) -> None:
    assert (
        funding_event_applies(
            T0 + timedelta(minutes=event_minute),
            position_opened_at=T0 + timedelta(minutes=1),
            position_closed_at=T0 + timedelta(minutes=3),
        )
        is expected
    )


def test_position_funding_cashflow_filters_events_and_sums_correctly() -> None:
    rows = (
        event(minute=0),
        event(minute=1),
        event(rate=-0.0005, minute=2),
        event(minute=3),
        event(minute=4),
    )
    paid = position_funding_cashflow_paid(
        rows,
        source="binance",
        instrument="BTC-USDC-PERP",
        direction="LONG",
        quantity=0.2,
        position_opened_at=T0,
        position_closed_at=T0 + timedelta(minutes=4),
    )
    assert paid == pytest.approx(30.0)


def test_position_funding_rejects_cross_venue_and_out_of_order_data() -> None:
    with pytest.raises(ValueError, match="does not match position"):
        position_funding_cashflow_paid(
            (event(source="hyperliquid", basis="oracle"),),
            source="binance",
            instrument="BTC-USDC-PERP",
            direction="LONG",
            quantity=0.1,
            position_opened_at=T0,
            position_closed_at=T0 + timedelta(minutes=5),
        )
    with pytest.raises(ValueError, match="strictly chronological"):
        position_funding_cashflow_paid(
            (event(minute=2), event(minute=1)),
            source="binance",
            instrument="BTC-USDC-PERP",
            direction="LONG",
            quantity=0.1,
            position_opened_at=T0,
            position_closed_at=T0 + timedelta(minutes=5),
        )


def test_funding_rejects_naive_timestamps_and_invalid_prices() -> None:
    naive = FundingEvent(
        source="binance",
        instrument="BTC-USDC-PERP",
        timestamp=datetime(2026, 1, 1),
        funding_rate=0.001,
        reference_price=100_000.0,
        price_basis="mark",
        retrieved_at=T0,
    )
    with pytest.raises(ValueError, match="timezone-aware"):
        naive.validate()
    invalid = event(price=0.0)
    with pytest.raises(ValueError, match="reference price"):
        invalid.validate()
