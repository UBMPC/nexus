import asyncio
import json
from collections.abc import MutableMapping
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import FastAPI

from nexus.api.v1.routes import router
from nexus.core.config import Settings
from nexus.domain.market_data import Candle
from nexus.domain.production_replay import HistoricalOrderBookSnapshot


class CoverageRepository:
    def __init__(self) -> None:
        start = datetime(2026, 1, 1, tzinfo=UTC)
        self.candles = tuple(
            Candle(
                start + timedelta(minutes=index),
                100.0,
                101.0,
                99.0,
                100.0,
                10.0,
            )
            for index in range(336)
        )
        self.books = tuple(
            HistoricalOrderBookSnapshot(
                source="hyperliquid",
                timestamp=candle.timestamp + timedelta(minutes=1),
                best_bid=99.99,
                best_ask=100.01,
                bid_depth=10.0,
                ask_depth=10.0,
            )
            for candle in self.candles
        )

    def historical_replay_data(
        self,
        source: str,
        start_at: datetime,
        end_at: datetime,
        *,
        candle_limit: int = 100_000,
        order_book_limit: int = 500_000,
    ) -> tuple[tuple[Candle, ...], tuple[HistoricalOrderBookSnapshot, ...]]:
        assert source == "hyperliquid"
        return self.candles, self.books


def app() -> FastAPI:
    application = FastAPI()
    application.include_router(router)
    application.state.settings = Settings(
        api_token="test-api-token-with-at-least-thirty-two-characters",
        database_url="postgresql+psycopg://unused:unused@localhost/unused",
    )
    application.state.repository = CoverageRepository()
    return application


def request(
    application: FastAPI,
    path: str,
    *,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, Any]]:
    async def send_request() -> tuple[int, dict[str, Any]]:
        response_status = 500
        response_body = bytearray()
        request_sent = False

        async def receive() -> dict[str, Any]:
            nonlocal request_sent
            if not request_sent:
                request_sent = True
                return {"type": "http.request", "body": b"", "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message: MutableMapping[str, Any]) -> None:
            nonlocal response_status
            if message["type"] == "http.response.start":
                response_status = message["status"]
            elif message["type"] == "http.response.body":
                response_body.extend(message.get("body", b""))

        scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.3"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": (
                b"source=hyperliquid&start_at=2026-01-01T00%3A00%3A00%2B00%3A00"
                b"&end_at=2026-01-01T05%3A36%3A00%2B00%3A00"
                if "binance_btcusdt" not in path
                else b""
            ),
            "headers": [
                (key.lower().encode(), value.encode()) for key, value in (headers or {}).items()
            ],
            "server": ("testserver", 80),
            "client": ("testclient", 12345),
            "root_path": "",
            "state": {},
        }
        await application(scope, receive, send)
        return response_status, json.loads(response_body or b"{}")

    return asyncio.run(send_request())


def test_backtesting_coverage_endpoint_requires_authentication() -> None:
    status_code, _ = request(app(), "/api/v1/backtesting/coverage")

    assert status_code == 401


def test_backtesting_coverage_endpoint_returns_source_scoped_report() -> None:
    status_code, body = request(
        app(),
        "/api/v1/backtesting/coverage",
        headers={"Authorization": "Bearer test-api-token-with-at-least-thirty-two-characters"},
    )

    assert status_code == 200
    assert body["source"] == "hyperliquid"
    assert body["interval_complete"] is True
    assert body["replay_ready"] is True
    assert body["candidate_decision_boundary_count"] == 6
    assert body["boundaries_with_fresh_book"] == 6
    assert body["fresh_book_boundary_coverage_pct"] == 100.0


def test_backtesting_coverage_endpoint_rejects_unknown_venue() -> None:
    application = app()

    async def send_request() -> tuple[int, dict[str, Any]]:
        response_status = 500
        response_body = bytearray()

        async def receive() -> dict[str, Any]:
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message: MutableMapping[str, Any]) -> None:
            nonlocal response_status
            if message["type"] == "http.response.start":
                response_status = message["status"]
            elif message["type"] == "http.response.body":
                response_body.extend(message.get("body", b""))

        scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.3"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": "/api/v1/backtesting/coverage",
            "raw_path": b"/api/v1/backtesting/coverage",
            "query_string": (
                b"source=binance_btcusdt&start_at=2026-01-01T00%3A00%3A00%2B00%3A00"
                b"&end_at=2026-01-01T05%3A36%3A00%2B00%3A00"
            ),
            "headers": [
                (
                    b"authorization",
                    b"Bearer test-api-token-with-at-least-thirty-two-characters",
                )
            ],
            "server": ("testserver", 80),
            "client": ("testclient", 12345),
            "root_path": "",
            "state": {},
        }
        await application(scope, receive, send)
        return response_status, json.loads(response_body or b"{}")

    status_code, _ = asyncio.run(send_request())
    assert status_code == 422
