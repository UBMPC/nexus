from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot
from nexus.infrastructure.market_data.http_json import request_json


class HyperliquidAdapter:
    source = "hyperliquid"
    endpoint = "https://api.hyperliquid.xyz/info"

    def __init__(self, coin: str = "BTC", timeout: float = 8.0) -> None:
        self.coin, self.timeout = coin, timeout

    async def fetch_snapshot(self, limit: int = 300) -> MarketSnapshot:
        now_ms = int(datetime.now(UTC).timestamp() * 1000)
        payload, mids = await asyncio.gather(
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
                payload={"type": "allMids"},
                timeout=self.timeout,
            ),
        )
        if not isinstance(payload, list) or not isinstance(mids, dict) or self.coin not in mids:
            raise ValueError("Unexpected Hyperliquid BTC response")
        candles = tuple(
            Candle(
                datetime.fromtimestamp(int(row["t"]) / 1000, UTC),
                float(row["o"]),
                float(row["h"]),
                float(row["l"]),
                float(row["c"]),
                float(row["v"]),
            )
            for row in payload[-limit:]
        )
        snapshot = MarketSnapshot(
            "hyperliquid", INSTRUMENT, datetime.now(UTC), float(mids[self.coin]), candles
        )
        snapshot.validate()
        return snapshot
