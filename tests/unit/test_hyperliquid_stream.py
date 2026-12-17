from __future__ import annotations

from datetime import UTC, datetime, timedelta

from nexus.domain.market_data import INSTRUMENT, Candle
from nexus.infrastructure.market_data.hyperliquid import HyperliquidAdapter


def test_websocket_snapshot_merges_closed_candles_and_fresh_book() -> None:
    now = datetime.now(UTC).replace(second=0, microsecond=0)
    adapter = HyperliquidAdapter()
    adapter._history = tuple(
        Candle(
            now - timedelta(minutes=41 - index),
            100.0 + index,
            102.0 + index,
            99.0 + index,
            101.0 + index,
            10.0,
        )
        for index in range(40)
    )
    adapter._stream_connected = True
    adapter._stream_last_message_at = now
    adapter._accept_stream_book(
        {
            "time": int((now - timedelta(seconds=2)).timestamp() * 1000),
            "levels": [
                [{"px": "140.0", "sz": "2.0"}],
                [{"px": "140.2", "sz": "3.0"}],
            ],
        },
        now,
    )
    adapter._accept_stream_candle(
        {
            "t": int((now - timedelta(minutes=1)).timestamp() * 1000),
            "T": int(now.timestamp() * 1000),
            "o": "140.0",
            "h": "141.0",
            "l": "139.0",
            "c": "140.5",
            "v": "12.0",
        },
        now,
        500,
    )

    snapshot = adapter._build_stream_snapshot(now, 500)
    snapshot.validate(now)

    assert snapshot.instrument == INSTRUMENT
    assert snapshot.source == "hyperliquid"
    assert len(snapshot.candles) == 41
    assert snapshot.candles[-1].close == 140.5
    assert snapshot.best_bid == 140.0
    assert snapshot.best_ask == 140.2
    assert snapshot.book_observed_at == now


def test_websocket_ignores_unclosed_candle_and_stale_book() -> None:
    now = datetime.now(UTC).replace(second=0, microsecond=0)
    adapter = HyperliquidAdapter()
    adapter._accept_stream_candle(
        {
            "t": int(now.timestamp() * 1000),
            "T": int((now + timedelta(minutes=1)).timestamp() * 1000),
            "o": "140.0",
            "h": "141.0",
            "l": "139.0",
            "c": "140.5",
            "v": "12.0",
        },
        now,
        500,
    )
    adapter._accept_stream_book(
        {
            "time": int((now - timedelta(seconds=11)).timestamp() * 1000),
            "levels": [
                [{"px": "140.0", "sz": "2.0"}],
                [{"px": "140.2", "sz": "3.0"}],
            ],
        },
        now,
    )

    assert adapter._stream_candles == {}
    assert adapter._stream_book is None
