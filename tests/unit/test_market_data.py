from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.market_data import Candle, MarketSnapshot


def sample_candles(now: datetime) -> tuple[Candle, ...]:
    return tuple(
        Candle(
            now - timedelta(minutes=39 - index),
            100.0 + index,
            102.0 + index,
            99.0 + index,
            101.0 + index,
            10.0 + index,
        )
        for index in range(40)
    )


def test_validates_top_of_book_and_computes_imbalance() -> None:
    now = datetime.now(UTC)
    snapshot = MarketSnapshot(
        "hyperliquid",
        "BTC-USDC-PERP",
        now,
        100.0,
        sample_candles(now),
        99.9,
        100.1,
        60.0,
        40.0,
    )

    snapshot.validate(now)

    assert snapshot.book_imbalance == 0.2


def test_rejects_mid_price_outside_best_bid_ask() -> None:
    now = datetime.now(UTC)
    snapshot = MarketSnapshot(
        "hyperliquid",
        "BTC-USDC-PERP",
        now,
        101.0,
        sample_candles(now),
        99.9,
        100.1,
        60.0,
        40.0,
    )

    with pytest.raises(ValueError, match="outside the best bid/ask"):
        snapshot.validate(now)


def test_rejects_partial_order_book_snapshot() -> None:
    now = datetime.now(UTC)
    snapshot = MarketSnapshot(
        "hyperliquid",
        "BTC-USDC-PERP",
        now,
        100.0,
        sample_candles(now),
        99.9,
        100.1,
    )

    with pytest.raises(ValueError, match="incomplete"):
        snapshot.validate(now)



def test_rejects_order_book_receipt_after_snapshot_time() -> None:
    now = datetime.now(UTC)
    snapshot = MarketSnapshot(
        "hyperliquid",
        "BTC-USDC-PERP",
        now,
        100.0,
        sample_candles(now),
        99.9,
        100.1,
        60.0,
        40.0,
        book_received_at=now + timedelta(seconds=1),
    )

    with pytest.raises(ValueError, match="order-book receipt timestamp"):
        snapshot.validate(now)
