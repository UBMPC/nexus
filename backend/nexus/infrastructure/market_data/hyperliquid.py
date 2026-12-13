from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException

from nexus.domain.funding import FundingEvent
from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot
from nexus.infrastructure.market_data.http_json import request_json

LOGGER = logging.getLogger(__name__)
WEBSOCKET_ENDPOINT = "wss://api.hyperliquid.xyz/ws"


class HyperliquidAdapter:
    source = "hyperliquid"
    endpoint = "https://api.hyperliquid.xyz/info"

    def __init__(self, coin: str = "BTC", timeout: float = 8.0) -> None:
        self.coin, self.timeout = coin, timeout
        self._history: tuple[Candle, ...] = ()
        self._stream_candles: dict[datetime, Candle] = {}
        self._stream_book: tuple[float, float, float, float] | None = None
        self._stream_book_at: datetime | None = None
        self._stream_book_received_at: datetime | None = None
        self._stream_connected = False
        self._stream_last_message_at: datetime | None = None
        self._stream_error: str | None = None

    @property
    def websocket_connected(self) -> bool:
        return self._stream_is_fresh(datetime.now(UTC))

    @property
    def websocket_last_error(self) -> str | None:
        return self._stream_error

    async def fetch_funding_history(
        self, start_at: datetime, end_at: datetime
    ) -> tuple[FundingEvent, ...]:
        if (
            start_at.tzinfo is None
            or end_at.tzinfo is None
            or start_at >= end_at
        ):
            raise ValueError("Funding history bounds must be aware and increasing")
        if self.coin != "BTC":
            raise ValueError("Only Hyperliquid BTC funding is permitted")
        start_ms = int(start_at.timestamp() * 1000)
        end_ms = int(end_at.timestamp() * 1000)
        payload = await asyncio.to_thread(
            request_json,
            self.endpoint,
            method="POST",
            payload={
                "type": "fundingHistory",
                "coin": self.coin,
                "startTime": start_ms,
                "endTime": end_ms,
            },
            timeout=self.timeout,
        )
        if not isinstance(payload, list):
            raise TypeError("Unexpected Hyperliquid funding-history response")
        retrieved_at = datetime.now(UTC)
        events: list[FundingEvent] = []
        previous_at: datetime | None = None
        for row in payload:
            if not isinstance(row, dict) or row.get("coin") != self.coin:
                raise ValueError("Hyperliquid funding event coin does not match BTC")
            timestamp = datetime.fromtimestamp(int(row["time"]) / 1000, UTC)
            if not start_at.astimezone(UTC) <= timestamp <= end_at.astimezone(UTC):
                raise ValueError("Hyperliquid funding event is outside requested bounds")
            if previous_at is not None and timestamp <= previous_at:
                raise ValueError("Hyperliquid funding events are not strictly chronological")
            previous_at = timestamp
            event = FundingEvent(
                    source="hyperliquid",
                    instrument=INSTRUMENT,
                    timestamp=timestamp,
                    funding_rate=float(row["fundingRate"]),
                    reference_price=None,
                    price_basis=None,
                    retrieved_at=retrieved_at,
                    raw_payload=dict(row),
                )
            event.validate()
            events.append(event)
        return tuple(events)

    async def fetch_snapshot(self, limit: int = 500) -> MarketSnapshot:
        now = datetime.now(UTC)
        if self._stream_is_fresh(now):
            try:
                snapshot = self._build_stream_snapshot(now, limit)
                snapshot.validate(now)
                return snapshot
            except (ValueError, TypeError):
                LOGGER.warning(
                    "Hyperliquid WebSocket snapshot failed validation; using REST repair"
                )
        return await self._fetch_rest_snapshot(limit)

    async def run_stream(self, limit: int = 500) -> None:
        try:
            await self._fetch_rest_snapshot(limit)
        except (OSError, TimeoutError, ValueError, TypeError) as error:
            self._stream_error = f"Initial REST history unavailable: {error}"
            LOGGER.warning(self._stream_error)

        backoff = 1.0
        while True:
            try:
                async with connect(
                    WEBSOCKET_ENDPOINT,
                    open_timeout=self.timeout,
                    close_timeout=5,
                    ping_interval=20,
                    ping_timeout=20,
                    max_size=1_000_000,
                ) as websocket:
                    self._stream_connected = True
                    self._stream_error = None
                    backoff = 1.0
                    await websocket.send(
                        json.dumps(
                            {
                                "method": "subscribe",
                                "subscription": {
                                    "type": "candle",
                                    "coin": self.coin,
                                    "interval": "1m",
                                },
                            }
                        )
                    )
                    await websocket.send(
                        json.dumps(
                            {
                                "method": "subscribe",
                                "subscription": {"type": "l2Book", "coin": self.coin},
                            }
                        )
                    )
                    async for raw_message in websocket:
                        self._handle_stream_message(json.loads(raw_message), limit)
            except asyncio.CancelledError:
                self._stream_connected = False
                raise
            except (
                OSError,
                TimeoutError,
                WebSocketException,
                ValueError,
                TypeError,
                KeyError,
            ) as error:
                self._stream_connected = False
                self._stream_error = str(error)
                LOGGER.warning(
                    "Hyperliquid WebSocket disconnected; reconnecting in %.1fs: %s",
                    backoff,
                    error,
                )
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 30.0)

    def _stream_is_fresh(self, now: datetime) -> bool:
        return bool(
            self._stream_connected
            and self._stream_last_message_at is not None
            and (now - self._stream_last_message_at).total_seconds() <= 10
            and self._stream_book is not None
            and self._stream_book_at is not None
            and (now - self._stream_book_at).total_seconds() <= 10
            and self._stream_book_received_at is not None
            and (now - self._stream_book_received_at).total_seconds() <= 10
            and len(self._history) >= 30
        )

    def _handle_stream_message(self, message: Any, limit: int) -> None:
        if not isinstance(message, dict):
            return
        channel = message.get("channel")
        data = message.get("data")
        now = datetime.now(UTC)
        if channel == "candle" and isinstance(data, dict):
            self._accept_stream_candle(data, now, limit)
        elif channel == "l2Book" and isinstance(data, dict):
            self._accept_stream_book(data, now)
        else:
            return
        self._stream_last_message_at = now

    def _accept_stream_candle(self, data: dict[str, Any], now: datetime, limit: int) -> None:
        close_time_ms = int(data["T"])
        if close_time_ms > int(now.timestamp() * 1000):
            return
        candle = Candle(
            datetime.fromtimestamp(int(data["t"]) / 1000, UTC),
            float(data["o"]),
            float(data["h"]),
            float(data["l"]),
            float(data["c"]),
            float(data["v"]),
        )
        if self._history and candle.timestamp < self._history[-1].timestamp - timedelta(minutes=1):
            return
        self._stream_candles[candle.timestamp] = candle
        if len(self._stream_candles) > limit:
            oldest = min(self._stream_candles)
            del self._stream_candles[oldest]

    def _accept_stream_book(self, data: dict[str, Any], now: datetime) -> None:
        levels = data.get("levels")
        if not isinstance(levels, list) or len(levels) != 2:
            return
        bids, asks = levels
        if not isinstance(bids, list) or not isinstance(asks, list) or not bids or not asks:
            return
        best_bid = float(bids[0]["px"])
        best_ask = float(asks[0]["px"])
        bid_depth = sum(float(level["sz"]) for level in bids[:5])
        ask_depth = sum(float(level["sz"]) for level in asks[:5])
        book_time = datetime.fromtimestamp(
            int(data.get("time", now.timestamp() * 1000)) / 1000, UTC
        )
        age_seconds = (now - book_time).total_seconds()
        if age_seconds < -2 or age_seconds > 10:
            return
        self._stream_book = best_bid, best_ask, bid_depth, ask_depth
        self._stream_book_at = book_time
        self._stream_book_received_at = now

    def _build_stream_snapshot(self, now: datetime, limit: int) -> MarketSnapshot:
        if self._stream_book is None:
            raise ValueError("Hyperliquid WebSocket order book is unavailable")
        best_bid, best_ask, bid_depth, ask_depth = self._stream_book
        candles_by_time = {candle.timestamp: candle for candle in self._history}
        candles_by_time.update(self._stream_candles)
        candles = tuple(sorted(candles_by_time.values(), key=lambda item: item.timestamp)[-limit:])
        return MarketSnapshot(
            "hyperliquid",
            INSTRUMENT,
            now,
            (best_bid + best_ask) / 2,
            candles,
            best_bid,
            best_ask,
            bid_depth,
            ask_depth,
            book_received_at=self._stream_book_received_at or now,
        )

    async def _fetch_rest_snapshot(self, limit: int) -> MarketSnapshot:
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
        received_at = datetime.now(UTC)
        completed = tuple(
            candle for candle in candles if candle.timestamp + timedelta(minutes=1) <= received_at
        )
        snapshot = MarketSnapshot(
            "hyperliquid",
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
        self._history = completed
        self._stream_book = best_bid, best_ask, bid_depth, ask_depth
        self._stream_book_at = received_at
        self._stream_book_received_at = received_at
        return snapshot
