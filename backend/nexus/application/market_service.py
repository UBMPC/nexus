from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Protocol

from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import FeedStatus, MarketSnapshot
from nexus.domain.risk import RiskConfig, RiskDecision, evaluate_risk
from nexus.domain.signals import TradingSignal, generate_signal
from nexus.infrastructure.market_data.source_manager import SourceManager


class MarketRepositoryPort(Protocol):
    def save_snapshot(
        self, snapshot: MarketSnapshot, signal: TradingSignal, risk: RiskDecision
    ) -> None: ...

    def save_quote(self, snapshot: MarketSnapshot) -> None: ...


class SnapshotAdapter(Protocol):
    async def fetch_snapshot(self, limit: int = 500) -> MarketSnapshot: ...


class MarketService:
    def __init__(
        self,
        primary: SnapshotAdapter,
        fallback: SnapshotAdapter,
        *,
        candle_limit: int = 500,
        stale_after_seconds: float = 20.0,
        repository: MarketRepositoryPort | None = None,
    ) -> None:
        self.primary, self.fallback = primary, fallback
        self.candle_limit = candle_limit
        self.repository = repository
        self.persistence_healthy = False
        self.persistence_error: str | None = None
        self._quote_persistence_healthy = False
        self._candle_persistence_healthy = False
        self._last_persisted_key: tuple[str, datetime] | None = None
        self._last_analysis_key: tuple[str, datetime] | None = None
        self.sources = SourceManager(stale_after_seconds=stale_after_seconds)
        self._lock = asyncio.Lock()
        self.last_poll_at: datetime | None = None
        self.last_poll_error: str | None = None
        self.last_analysis_error: str | None = None
        self.risk_config = RiskConfig()
        self.latest_signal: TradingSignal | None = None
        self.latest_risk: RiskDecision | None = None

    async def poll_once(self) -> MarketSnapshot | None:
        async with self._lock:
            self.last_poll_at = datetime.now(UTC)
            primary_snapshot: MarketSnapshot | None = None
            try:
                primary_snapshot = await self.primary.fetch_snapshot(self.candle_limit)
                self.sources.accept_primary(primary_snapshot)
            except Exception as exc:  # noqa: BLE001
                self.sources.record_primary_error(exc)
                self.last_poll_error = self.sources.last_error

            if (
                primary_snapshot is not None
                and self.sources.active_source == "hyperliquid"
            ):
                self.last_poll_error = None
                await self._process_snapshot(primary_snapshot)
                return primary_snapshot

            try:
                fallback_snapshot = await self.fallback.fetch_snapshot(self.candle_limit)
                self.sources.accept_fallback(fallback_snapshot)
            except Exception as exc:  # noqa: BLE001
                self.last_poll_error = (
                    f"{self.last_poll_error or ''}; Binance fallback: {type(exc).__name__}: {exc}"
                )[:500]
                return self.current_snapshot()

            await self._process_snapshot(fallback_snapshot)
            return fallback_snapshot

    async def _process_snapshot(self, snapshot: MarketSnapshot) -> None:
        try:
            self._recalculate()
        except Exception as exc:  # noqa: BLE001
            self.last_analysis_error = f"{type(exc).__name__}: {exc}"[:300]
            return
        self.last_analysis_error = None
        # Quotes are recorded every poll; candles and signal revisions only once per closed bar.
        await self._persist_quote(snapshot)
        await self._persist_if_new(snapshot)

    def _recalculate(self) -> None:
        snapshot = self.current_snapshot()
        if snapshot is None:
            self.latest_signal = None
            self.latest_risk = None
            self._last_analysis_key = None
            return
        key = (snapshot.source, snapshot.candles[-1].timestamp)
        if key == self._last_analysis_key:
            return
        self._last_analysis_key = key
        self.latest_signal = generate_signal(
            snapshot,
            calculate_indicators(snapshot.candles, snapshot.book_imbalance),
        )
        self.latest_risk = evaluate_risk(self.latest_signal, self.risk_config)

    async def _persist_if_new(self, snapshot: MarketSnapshot) -> None:
        if self.repository is None or self.latest_signal is None or self.latest_risk is None:
            return
        key = (snapshot.source, snapshot.candles[-1].timestamp)
        if key == self._last_persisted_key:
            self.persistence_healthy = (
                self._quote_persistence_healthy and self._candle_persistence_healthy
            )
            return
        try:
            await asyncio.to_thread(
                self.repository.save_snapshot, snapshot, self.latest_signal, self.latest_risk
            )
            self._last_persisted_key = key
            self._candle_persistence_healthy = True
            self.persistence_healthy = (
                self._quote_persistence_healthy and self._candle_persistence_healthy
            )
            self.persistence_error = None if self.persistence_healthy else self.persistence_error
        except Exception as exc:  # noqa: BLE001
            self._candle_persistence_healthy = False
            self.persistence_healthy = False
            self.persistence_error = f"{type(exc).__name__}: {exc}"[:300]

    async def _persist_quote(self, snapshot: MarketSnapshot) -> None:
        if self.repository is None:
            return
        try:
            await asyncio.to_thread(self.repository.save_quote, snapshot)
            self._quote_persistence_healthy = True
            self.persistence_healthy = (
                self._quote_persistence_healthy and self._candle_persistence_healthy
            )
            if self.persistence_healthy:
                self.persistence_error = None
        except Exception as exc:  # noqa: BLE001
            self._quote_persistence_healthy = False
            self.persistence_healthy = False
            self.persistence_error = f"{type(exc).__name__}: {exc}"[:300]

    def current_snapshot(self) -> MarketSnapshot | None:
        return self.sources.active_snapshot if self.sources.status().active_source else None

    def feed_status(self) -> FeedStatus:
        return self.sources.status()


    def configure_risk(self, config: RiskConfig) -> None:
        self.risk_config = config
        if self.latest_signal is not None:
            self.latest_risk = evaluate_risk(self.latest_signal, config)

    async def run(self, poll_seconds: float) -> None:
        while True:
            await self.poll_once()
            await asyncio.sleep(poll_seconds)
