from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from urllib.parse import parse_qs, urlparse

import pytest

from nexus.infrastructure.market_data.binance import BinanceFallbackAdapter
from nexus.infrastructure.market_data.hyperliquid import HyperliquidAdapter

START = datetime(2026, 1, 1, tzinfo=UTC)
END = START + timedelta(days=1)


def test_hyperliquid_funding_adapter_preserves_rate_and_does_not_invent_oracle_price(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}

    def fake_request(
        url: str, *, method: str, payload: dict[str, object], timeout: float
    ) -> list[dict[str, object]]:
        captured.update({"url": url, "method": method, "payload": payload, "timeout": timeout})
        return [
            {
                "coin": "BTC",
                "fundingRate": "0.0001",
                "premium": "0.0002",
                "time": int((START + timedelta(hours=1)).timestamp() * 1000),
            }
        ]

    monkeypatch.setattr("nexus.infrastructure.market_data.hyperliquid.request_json", fake_request)
    rows = asyncio.run(HyperliquidAdapter().fetch_funding_history(START, END))

    assert captured["method"] == "POST"
    assert captured["payload"] == {
        "type": "fundingHistory",
        "coin": "BTC",
        "startTime": int(START.timestamp() * 1000),
        "endTime": int(END.timestamp() * 1000),
    }
    assert len(rows) == 1
    assert rows[0].funding_rate == pytest.approx(0.0001)
    assert rows[0].reference_price is None
    assert rows[0].price_basis is None
    assert rows[0].raw_payload is not None
    assert rows[0].raw_payload["premium"] == "0.0002"


def test_hyperliquid_funding_adapter_rejects_wrong_coin_and_unsorted_events(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_request(*_args: object, **_kwargs: object) -> list[dict[str, object]]:
        return [{"coin": "ETH", "fundingRate": "0.1", "time": int(START.timestamp() * 1000)}]

    monkeypatch.setattr("nexus.infrastructure.market_data.hyperliquid.request_json", fake_request)
    with pytest.raises(ValueError, match="coin does not match"):
        asyncio.run(HyperliquidAdapter().fetch_funding_history(START, END))


def test_binance_funding_adapter_paginates_and_uses_event_mark_price(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[dict[str, list[str]]] = []

    def fake_request(url: str, *, timeout: float) -> list[dict[str, str]]:
        query = parse_qs(urlparse(url).query)
        calls.append(query)
        if len(calls) == 1:
            return [
                {
                    "symbol": "BTCUSDC",
                    "fundingTime": str(int((START + timedelta(hours=1)).timestamp() * 1000)),
                    "fundingRate": "0.0001",
                    "markPrice": "100000.0",
                    "rateType": "Regular",
                },
                {
                    "symbol": "BTCUSDC",
                    "fundingTime": str(int((START + timedelta(hours=9)).timestamp() * 1000)),
                    "fundingRate": "-0.0002",
                    "markPrice": "101000.0",
                    "rateType": "Regular",
                },
            ]
        return [
            {
                "symbol": "BTCUSDC",
                "fundingTime": str(int((START + timedelta(hours=17)).timestamp() * 1000)),
                "fundingRate": "0.0003",
                "markPrice": "102000.0",
                "rateType": "Special",
            }
        ]

    monkeypatch.setattr("nexus.infrastructure.market_data.binance.request_json", fake_request)
    rows = asyncio.run(BinanceFallbackAdapter().fetch_funding_history(START, END, page_size=2))

    assert len(calls) == 2
    assert calls[0]["symbol"] == ["BTCUSDC"]
    assert calls[1]["startTime"] == [
        str(int((START + timedelta(hours=9)).timestamp() * 1000) + 1)
    ]
    assert [row.reference_price for row in rows] == [100000.0, 101000.0, 102000.0]
    assert [row.price_basis for row in rows] == ["mark", "mark", "mark"]
    assert rows[-1].rate_type == "Special"


def test_binance_funding_adapter_rejects_wrong_symbol_and_bad_page_size(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_request(*_args: object, **_kwargs: object) -> list[dict[str, str]]:
        return [
            {
                "symbol": "BTCUSDT",
                "fundingTime": str(int(START.timestamp() * 1000)),
                "fundingRate": "0.1",
            }
        ]

    monkeypatch.setattr("nexus.infrastructure.market_data.binance.request_json", fake_request)
    with pytest.raises(ValueError, match="page size"):
        asyncio.run(BinanceFallbackAdapter().fetch_funding_history(START, END, page_size=1001))
    with pytest.raises(ValueError, match="symbol does not match"):
        asyncio.run(BinanceFallbackAdapter().fetch_funding_history(START, END))
