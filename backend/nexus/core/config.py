from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Settings:
    api_token: str
    database_url: str
    hyperliquid_coin: str = "BTC"
    binance_symbol: str = "BTCUSDC"
    poll_seconds: float = 5.0
    stale_after_seconds: float = 20.0
    candle_limit: int = 500
    request_timeout_seconds: float = 8.0
    active_account_id: str = "main"

    @classmethod
    def from_env(cls) -> Settings:
        token = os.getenv("NEXUS_API_TOKEN", "").strip()
        database_url = os.getenv("NEXUS_DATABASE_URL", "").strip()
        if not database_url.startswith("postgresql+psycopg://"):
            raise RuntimeError("NEXUS_DATABASE_URL must use postgresql+psycopg://")
        if len(token) < 32:
            raise RuntimeError("NEXUS_API_TOKEN must be configured with at least 32 characters")
        poll = float(os.getenv("NEXUS_MARKET_POLL_SECONDS", "5"))
        stale = float(os.getenv("NEXUS_MARKET_STALE_SECONDS", "20"))
        limit = int(os.getenv("NEXUS_CANDLE_LIMIT", "500"))
        timeout = float(os.getenv("NEXUS_HTTP_TIMEOUT_SECONDS", "8"))
        active_account_id = os.getenv("NEXUS_ACTIVE_ACCOUNT_ID", "main").strip()
        if not active_account_id or len(active_account_id) > 64:
            raise RuntimeError("NEXUS_ACTIVE_ACCOUNT_ID must be 1-64 characters")
        if poll < 1 or stale <= poll or not 60 <= limit <= 500 or timeout < 1:
            raise RuntimeError("Invalid Nexus market-data runtime settings")
        coin = os.getenv("NEXUS_HYPERLIQUID_COIN", "BTC").strip()
        symbol = os.getenv("NEXUS_BINANCE_SYMBOL", "BTCUSDC").strip().upper()
        if coin != "BTC" or symbol != "BTCUSDC":
            raise RuntimeError("Initial source policy requires Hyperliquid BTC and Binance BTCUSDC")
        return cls(
            token, database_url, coin, symbol, poll, stale, limit, timeout, active_account_id
        )
