from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta

from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot
from nexus.infrastructure.market_data.http_json import request_json


class HyperliquidAdapter:
    source = "hyperliquid"
    endpoint = "https://api.hyperliquid.xyz/info"

    def __init__(self, coin: str = "BTC", timeout: float = 8.0) -> None:
        self.coin, self.timeout = coin, timeout

    async def fetch_snapshot(self, limit: int = 300) -> MarketSnapshot:
        now = datetime.now(UTC)
        now_ms = int(now.timestamp() * 1000)
        candle_payload, book_payload = await asyncio.gather(
            asyncio.to_thread(
                request_json,
                self.endpoint,
                method="POST",
                payload={
                    "type": "candleSnapshot",
                    "req": {
                        "coin": self.coin,
                        "interval": "1m",
                        "startTime": now_ms - limit * 60_000,
                        "endTime": now_ms,
                    },
                },
                timeout=self.timeout,
            ),
            asyncio.to_thread(
                request_json,
                self.endpoint,
                method="POST",
                payload={"type": "l2Book", "coin": self.coin},
                timeout=self.timeout,
            ),
        )
        if not isinstance(candle_payload, list) or not isinstance(book_payload, dict):
            raise TypeError("Unexpected Hyperliquid BTC response")
        levels = book_payload.get("levels")
        if not isinstance(levels, list) or len(levels) != 2 or not levels[0] or not levels[1]:
            raise ValueError("Hyperliquid BTC order book is empty or malformed")
        bids, asks = levels
        best_bid = float(bids[0]["px"])
        best_ask = float(asks[0]["px"])
        bid_depth = sum(float(level["sz"]) for level in bids[:5])
        ask_depth = sum(float(level["sz"]) for level in asks[:5])
        candles = tuple(
            Candle(
                datetime.fromtimestamp(int(row["t"]) / 1000, UTC),
                float(row["o"]),
                float(row["h"]),
                float(row["l"]),
                float(row["c"]),
                float(row["v"]),
            )
            for row in candle_payload[-limit:]
        )
        completed = tuple(c for c in candles if c.timestamp + timedelta(minutes=1) <= now)
        snapshot = MarketSnapshot(
            "hyperliquid",
            INSTRUMENT,
            now,
            (best_bid + best_ask) / 2,
            completed,
            best_bid,
            best_ask,
            bid_depth,
            ask_depth,
        )
        snapshot.validate(now)
        return snapshot
