from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import UTC, datetime
from typing import Protocol

from nexus.domain.indicators import calculate_indicators
from nexus.domain.market_data import INSTRUMENT, FeedStatus, MarketSnapshot
from nexus.domain.risk import RiskConfig, RiskDecision, evaluate_risk
from nexus.domain.signals import SignalStatus, TradingSignal, generate_signal
from nexus.infrastructure.market_data.source_manager import SourceManager


class MarketRepositoryPort(Protocol):
    def save_snapshot(
        self, snapshot: MarketSnapshot, signal: TradingSignal, risk: RiskDecision
    ) -> None: ...

    def save_quote(self, snapshot: MarketSnapshot) -> None: ...

    def save_signal_state(self, signal: TradingSignal, risk: RiskDecision) -> None: ...

    def create_paper_trade(
        self, signal: TradingSignal, risk: RiskDecision, account_id: str
    ) -> None: ...

    def update_paper_trades(self, snapshot: MarketSnapshot) -> None: ...

    def suspend_open_paper_trades(self, instrument: str) -> None: ...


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
        self._signal_persistence_healthy = True
        self._paper_trade_persistence_healthy = False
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

            if primary_snapshot is not None and self.sources.active_source == "hyperliquid":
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
                current = self.current_snapshot()
                await self._refresh_signal_lifecycle(current)
                if self.repository is not None:
                    try:
                        await asyncio.to_thread(
                            self.repository.suspend_open_paper_trades, INSTRUMENT
                        )
                        self._paper_trade_persistence_healthy = True
                        self._update_persistence_health()
                    except Exception as persistence_exc:  # noqa: BLE001
                        self._paper_trade_persistence_healthy = False
                        self.persistence_healthy = False
                        self.persistence_error = (
                            f"Paper-trade suspension: {type(persistence_exc).__name__}: {persistence_exc}"
                        )[:300]
                return current

            await self._process_snapshot(fallback_snapshot)
            return fallback_snapshot

    async def _process_snapshot(self, snapshot: MarketSnapshot) -> None:
        previous_signal = self.latest_signal
        try:
            self._recalculate()
        except Exception as exc:  # noqa: BLE001
            self.last_analysis_error = f"{type(exc).__name__}: {exc}"[:300]
            return
        self.last_analysis_error = None
        current_signal = self.latest_signal
        if (
            previous_signal is not None
            and current_signal is not None
            and previous_signal is not current_signal
            and previous_signal.status in ("ACTIVE", "SUSPENDED")
        ):
            superseded = replace(previous_signal, status="SUPERSEDED", actionability="NO_TRADE")
            superseded_risk = evaluate_risk(superseded, self.risk_config)
            await self._persist_signal_state(superseded, superseded_risk)
        await self._refresh_signal_lifecycle(snapshot)
        await self._persist_quote(snapshot)
        await self._persist_if_new(snapshot)
        await self._process_paper_trades(snapshot)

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
        signal = generate_signal(
            snapshot,
            calculate_indicators(snapshot.candles, snapshot.book_imbalance),
        )
        risk = evaluate_risk(signal, self.risk_config)
        self.latest_signal = signal
        self.latest_risk = risk
        self._last_analysis_key = key

    async def _refresh_signal_lifecycle(self, snapshot: MarketSnapshot | None) -> None:
        signal = self.latest_signal
        if signal is None or signal.status in ("NO_TRADE", "EXPIRED", "INVALIDATED", "SUPERSEDED"):
            return
        now = datetime.now(UTC)
        next_status: SignalStatus
        if now >= signal.expires_at:
            next_status = "EXPIRED"
        elif snapshot is None:
            next_status = "SUSPENDED"
        elif signal.stop is not None and (
            (signal.direction == "LONG" and snapshot.mid_price <= signal.stop)
            or (signal.direction == "SHORT" and snapshot.mid_price >= signal.stop)
        ):
            next_status = "INVALIDATED"
        else:
            next_status = "ACTIVE"
        if next_status == signal.status:
            return
        actionability = "REQUIRES_RISK_APPROVAL" if next_status == "ACTIVE" else next_status
        updated = replace(signal, status=next_status, actionability=actionability)
        self.latest_signal = updated
        self.latest_risk = evaluate_risk(updated, self.risk_config)
        await self._persist_signal_state(updated, self.latest_risk)

    async def _process_paper_trades(self, snapshot: MarketSnapshot) -> None:
        if self.repository is None or self.latest_signal is None or self.latest_risk is None:
            return
        try:
            await asyncio.to_thread(
                self.repository.create_paper_trade,
                self.latest_signal,
                self.latest_risk,
                self.risk_config.account_id or "",
            )
            await asyncio.to_thread(self.repository.update_paper_trades, snapshot)
            self._paper_trade_persistence_healthy = True
            self._update_persistence_health()
        except Exception as exc:  # noqa: BLE001
            self._paper_trade_persistence_healthy = False
            self.persistence_healthy = False
            self.persistence_error = f"Paper-trade persistence: {type(exc).__name__}: {exc}"[:300]

    async def _persist_signal_state(self, signal: TradingSignal, risk: RiskDecision) -> None:
        if self.repository is None:
            return
        try:
            await asyncio.to_thread(self.repository.save_signal_state, signal, risk)
            self._signal_persistence_healthy = True
            self._update_persistence_health()
        except Exception as exc:  # noqa: BLE001
            self._signal_persistence_healthy = False
            self.persistence_healthy = False
            self.persistence_error = f"{type(exc).__name__}: {exc}"[:300]

    async def _persist_if_new(self, snapshot: MarketSnapshot) -> None:
        if self.repository is None or self.latest_signal is None or self.latest_risk is None:
            return
        key = (snapshot.source, snapshot.candles[-1].timestamp)
        if key == self._last_persisted_key:
            self._update_persistence_health()
            return
        try:
            await asyncio.to_thread(
                self.repository.save_snapshot, snapshot, self.latest_signal, self.latest_risk
            )
            self._last_persisted_key = key
            self._candle_persistence_healthy = True
            self._update_persistence_health()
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
            self._update_persistence_health()
        except Exception as exc:  # noqa: BLE001
            self._quote_persistence_healthy = False
            self.persistence_healthy = False
            self.persistence_error = f"{type(exc).__name__}: {exc}"[:300]

    def _update_persistence_health(self) -> None:
        self.persistence_healthy = all(
            (
                self._quote_persistence_healthy,
                self._candle_persistence_healthy,
                self._signal_persistence_healthy,
                self._paper_trade_persistence_healthy,
            )
        )
        if self.persistence_healthy:
            self.persistence_error = None

    def configure_risk(self, config: RiskConfig) -> None:
        self.risk_config = config
        if self.latest_signal is not None:
            self.latest_risk = evaluate_risk(self.latest_signal, config)

    def current_snapshot(self) -> MarketSnapshot | None:
        return self.sources.active_snapshot if self.sources.status().active_source else None

    def feed_status(self) -> FeedStatus:
        return self.sources.status()

    async def run(self, poll_seconds: float) -> None:
        while True:
            await self.poll_once()
            await asyncio.sleep(poll_seconds)
