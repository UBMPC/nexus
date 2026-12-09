from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Protocol

from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import FeedStatus, MarketSnapshot
from nexus.domain.risk import RiskConfig, RiskDecision, evaluate_risk
from nexus.domain.signals import TradingSignal, generate_signal
from nexus.infrastructure.market_data.source_manager import SourceManager


class MarketRepositoryPort(Protocol):
    def save_snapshot(self, snapshot: MarketSnapshot, signal: TradingSignal, risk: RiskDecision) -> None: ...


class SnapshotAdapter(Protocol):
    async def fetch_snapshot(self, limit: int = 300) -> MarketSnapshot: ...


class MarketService:
    def __init__(self, primary: SnapshotAdapter, fallback: SnapshotAdapter, *,
                 candle_limit: int = 300, stale_after_seconds: float = 20.0,
                 repository: MarketRepositoryPort | None = None) -> None:
        self.primary, self.fallback = primary, fallback
        self.candle_limit = candle_limit
        self.sources = SourceManager(stale_after_seconds=stale_after_seconds)
        self._lock = asyncio.Lock()
        self.last_poll_at: datetime | None = None
        self.last_poll_error: str | None = None
        self.risk_config = RiskConfig()
        self.latest_signal: TradingSignal | None = None
        self.latest_risk: RiskDecision | None = None

    async def poll_once(self) -> MarketSnapshot | None:
        async with self._lock:
            self.last_poll_at = datetime.now(timezone.utc)
            try:
                primary_snapshot = await self.primary.fetch_snapshot(self.candle_limit)
                if self.sources.accept_primary(primary_snapshot):
                    self.last_poll_error = None
                    self._recalculate()
                    return primary_snapshot
            except Exception as exc:
                self.sources.record_primary_error(exc)
                self.last_poll_error = self.sources.last_error
            try:
                fallback_snapshot = await self.fallback.fetch_snapshot(self.candle_limit)
                self.sources.accept_fallback(fallback_snapshot)
                self._recalculate()
                return fallback_snapshot
            except Exception as exc:
                self.last_poll_error = f"{self.last_poll_error or ''}; Binance fallback: {type(exc).__name__}: {exc}"[:500]
                return self.current_snapshot()

    def _recalculate(self) -> None:
        snapshot = self.current_snapshot()
        if snapshot is None:
            self.latest_signal = self.latest_risk = None
            return
        self.latest_signal = generate_signal(snapshot, calculate_indicators(snapshot.candles))
        self.latest_risk = evaluate_risk(self.latest_signal, self.risk_config)

    def current_snapshot(self) -> MarketSnapshot | None:
        return self.sources.active_snapshot if self.sources.status().active_source else None

    def feed_status(self) -> FeedStatus:
        return self.sources.status()

    async def run(self, poll_seconds: float) -> None:
        while True:
            await self.poll_once()
            await asyncio.sleep(poll_seconds)
