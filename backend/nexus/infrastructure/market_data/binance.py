from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode

from nexus.domain.funding import FundingEvent
from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot
from nexus.infrastructure.market_data.http_json import request_json


class BinanceFallbackAdapter:
    source = "binance"
    endpoint = "https://fapi.binance.com"

    def __init__(self, symbol: str = "BTCUSDC", timeout: float = 8.0) -> None:
        if symbol != "BTCUSDC":
            raise ValueError("Only Binance BTCUSDC is permitted as fallback")
        self.symbol, self.timeout = symbol, timeout

    async def fetch_funding_history(
        self, start_at: datetime, end_at: datetime, *, page_size: int = 1000
    ) -> tuple[FundingEvent, ...]:
        if (
            start_at.tzinfo is None
            or end_at.tzinfo is None
            or start_at >= end_at
        ):
            raise ValueError("Funding history bounds must be aware and increasing")
        if not 1 <= page_size <= 1000:
            raise ValueError("Binance funding page size must be between 1 and 1000")
        start_ms = int(start_at.timestamp() * 1000)
        end_ms = int(end_at.timestamp() * 1000)
        cursor = start_ms
        retrieved_at = datetime.now(UTC)
        events: list[FundingEvent] = []
        previous_at: datetime | None = None
        while cursor <= end_ms:
            query = urlencode(
                {
                    "symbol": self.symbol,
                    "startTime": cursor,
                    "endTime": end_ms,
                    "limit": page_size,
                }
            )
            payload = await asyncio.to_thread(
                request_json,
                f"{self.endpoint}/fapi/v1/fundingRate?{query}",
                timeout=self.timeout,
            )
            if not isinstance(payload, list):
                raise TypeError("Unexpected Binance funding-history response")
            if not payload:
                break
            page_last_ms: int | None = None
            for row in payload:
                if not isinstance(row, dict) or row.get("symbol") != self.symbol:
                    raise ValueError("Binance funding event symbol does not match BTCUSDC")
                event_ms = int(row["fundingTime"])
                if event_ms < start_ms or event_ms > end_ms:
                    raise ValueError("Binance funding event is outside requested bounds")
                timestamp = datetime.fromtimestamp(event_ms / 1000, UTC)
                if previous_at is not None and timestamp <= previous_at:
                    raise ValueError("Binance funding events are not strictly chronological")
                previous_at = timestamp
                mark_raw = row.get("markPrice")
                reference_price = float(mark_raw) if mark_raw not in (None, "") else None
                event = FundingEvent(
                        source="binance",
                        instrument=INSTRUMENT,
                        timestamp=timestamp,
                        funding_rate=float(row["fundingRate"]),
                        reference_price=reference_price,
                        price_basis="mark" if reference_price is not None else None,
                        retrieved_at=retrieved_at,
                        rate_type=str(row["rateType"]) if row.get("rateType") else None,
                        raw_payload=dict(row),
                    )
                event.validate()
                events.append(event)
                page_last_ms = event_ms
            if len(payload) < page_size:
                break
            if page_last_ms is None or page_last_ms < cursor:
                raise ValueError("Binance funding pagination made no forward progress")
            cursor = page_last_ms + 1
        return tuple(events)

    async def fetch_funding_info(self) -> tuple[dict[str, object], ...]:
        payload = await asyncio.to_thread(
            request_json,
            f"{self.endpoint}/fapi/v1/fundingInfo",
            timeout=self.timeout,
        )
        if not isinstance(payload, list):
            raise TypeError("Unexpected Binance funding-info response")
        return tuple(
            dict(row)
            for row in payload
            if isinstance(row, dict) and row.get("symbol") == self.symbol
        )

    async def fetch_snapshot(self, limit: int = 500) -> MarketSnapshot:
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
