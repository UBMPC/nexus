from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot
from nexus.infrastructure.market_data.http_json import request_json


class BinanceFallbackAdapter:
    source = "binance"
    endpoint = "https://fapi.binance.com"

    def __init__(self, symbol: str = "BTCUSDC", timeout: float = 8.0) -> None:
        if symbol != "BTCUSDC":
            raise ValueError("Only Binance BTCUSDC is permitted as fallback")
        self.symbol, self.timeout = symbol, timeout

    async def fetch_snapshot(self, limit: int = 500) -> MarketSnapshot:
        now = datetime.now(UTC)
        candles_query = urlencode({"symbol": self.symbol, "interval": "1m", "limit": limit})
        depth_query = urlencode({"symbol": self.symbol, "limit": 20})
        rows, book = await asyncio.gather(
            asyncio.to_thread(
                request_json,
                f"{self.endpoint}/fapi/v1/klines?{candles_query}",
                timeout=self.timeout,
            ),
            asyncio.to_thread(
                request_json,
                f"{self.endpoint}/fapi/v1/depth?{depth_query}",
                timeout=self.timeout,
            ),
        )
        if not isinstance(rows, list) or not isinstance(book, dict):
            raise TypeError("Unexpected Binance BTCUSDC response")
        bids, asks = book.get("bids"), book.get("asks")
        if not isinstance(bids, list) or not isinstance(asks, list) or not bids or not asks:
            raise ValueError("Binance BTCUSDC order book is empty or malformed")
        best_bid, best_ask = float(bids[0][0]), float(asks[0][0])
        bid_depth = sum(float(level[1]) for level in bids[:5])
        ask_depth = sum(float(level[1]) for level in asks[:5])
        candles = tuple(
            Candle(
                datetime.fromtimestamp(int(row[0]) / 1000, UTC),
                float(row[1]),
                float(row[2]),
                float(row[3]),
                float(row[4]),
                float(row[5]),
            )
            for row in rows
        )
        received_at = datetime.now(UTC)
        completed = tuple(c for c in candles if c.timestamp + timedelta(minutes=1) <= received_at)
        snapshot = MarketSnapshot(
            "binance",
            INSTRUMENT,
            received_at,
            (best_bid + best_ask) / 2,
            completed,
            best_bid,
            best_ask,
            bid_depth,
            ask_depth,
            book_received_at=received_at,
        )
        snapshot.validate(received_at)
        return snapshot
