from datetime import UTC, datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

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


def client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    app.state.settings = Settings(
        api_token="test-api-token-with-at-least-thirty-two-characters",
        database_url="postgresql+psycopg://unused:unused@localhost/unused",
    )
    app.state.repository = CoverageRepository()
    return TestClient(app)


def test_backtesting_coverage_endpoint_requires_authentication() -> None:
    response = client().get(
        "/api/v1/backtesting/coverage",
        params={
            "source": "hyperliquid",
            "start_at": "2026-01-01T00:00:00+00:00",
            "end_at": "2026-01-01T05:36:00+00:00",
        },
    )

    assert response.status_code == 401


def test_backtesting_coverage_endpoint_returns_source_scoped_report() -> None:
    response = client().get(
        "/api/v1/backtesting/coverage",
        headers={"Authorization": "Bearer test-api-token-with-at-least-thirty-two-characters"},
        params={
            "source": "hyperliquid",
            "start_at": "2026-01-01T00:00:00+00:00",
            "end_at": "2026-01-01T05:36:00+00:00",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "hyperliquid"
    assert body["interval_complete"] is True
    assert body["replay_ready"] is True
    assert body["candidate_decision_boundary_count"] == 6
    assert body["boundaries_with_fresh_book"] == 6
    assert body["fresh_book_boundary_coverage_pct"] == 100.0


def test_backtesting_coverage_endpoint_rejects_unknown_venue() -> None:
    response = client().get(
        "/api/v1/backtesting/coverage",
        headers={"Authorization": "Bearer test-api-token-with-at-least-thirty-two-characters"},
        params={
            "source": "binance_btcusdt",
            "start_at": "2026-01-01T00:00:00+00:00",
            "end_at": "2026-01-01T05:36:00+00:00",
        },
    )

    assert response.status_code == 422
