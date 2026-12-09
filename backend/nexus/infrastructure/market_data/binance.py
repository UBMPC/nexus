from __future__ import annotations

import asyncio
from datetime import UTC, datetime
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

    async def fetch_snapshot(self, limit: int = 300) -> MarketSnapshot:
        candles_query = urlencode({"symbol": self.symbol, "interval": "1m", "limit": limit})
        ticker_query = urlencode({"symbol": self.symbol})
        rows, ticker = await asyncio.gather(
            asyncio.to_thread(
                request_json,
                f"{self.endpoint}/fapi/v1/klines?{candles_query}",
                timeout=self.timeout,
            ),
            asyncio.to_thread(
                request_json,
                f"{self.endpoint}/fapi/v1/ticker/price?{ticker_query}",
                timeout=self.timeout,
            ),
        )
        if not isinstance(rows, list) or not isinstance(ticker, dict):
            raise TypeError("Unexpected Binance BTCUSDC response")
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
        snapshot = MarketSnapshot(
            "binance", INSTRUMENT, datetime.now(UTC), float(ticker["price"]), candles
        )
        snapshot.validate()
        return snapshot
