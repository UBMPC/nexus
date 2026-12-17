from __future__ import annotations

from datetime import UTC, datetime

from nexus.domain.market_data import FeedStatus, MarketSnapshot, Source


class SourceManager:
    """Select one venue at a time; venue observations are never blended."""

    def __init__(self, stale_after_seconds: float = 20.0, recovery_confirmations: int = 3) -> None:
        self.stale_after_seconds = stale_after_seconds
        self.required_recovery_confirmations = recovery_confirmations
        self.active_source: Source | None = None
        self.active_snapshot: MarketSnapshot | None = None
        self.primary_healthy = False
        self.recovery_count = 0
        self.last_error: str | None = None
        self.last_success_at: datetime | None = None

    def accept_primary(self, snapshot: MarketSnapshot, now: datetime | None = None) -> bool:
        now = now or datetime.now(UTC)
        snapshot.validate(now)
        if snapshot.source != "hyperliquid":
            raise ValueError("Primary adapter returned a non-Hyperliquid snapshot")
        if (now - snapshot.received_at).total_seconds() > self.stale_after_seconds:
            raise ValueError("Hyperliquid snapshot receipt is stale")
        self.primary_healthy = True
        self.last_error = None
        if self.active_source == "binance":
            self.recovery_count += 1
            if self.recovery_count < self.required_recovery_confirmations:
                return False
        self.active_source, self.active_snapshot = "hyperliquid", snapshot
        self.last_success_at = snapshot.received_at
        self.recovery_count = self.required_recovery_confirmations
        return True

    def accept_fallback(self, snapshot: MarketSnapshot, now: datetime | None = None) -> bool:
        now = now or datetime.now(UTC)
        snapshot.validate(now)
        if snapshot.source != "binance":
            raise ValueError("Fallback adapter returned a non-Binance snapshot")
        if (now - snapshot.received_at).total_seconds() > self.stale_after_seconds:
            raise ValueError("Binance fallback snapshot receipt is stale")
        self.active_source, self.active_snapshot = "binance", snapshot
        self.last_success_at = snapshot.received_at
        return True

    def record_primary_error(self, error: Exception) -> None:
        self.primary_healthy = False
        self.recovery_count = 0
        self.last_error = f"Hyperliquid: {type(error).__name__}: {error}"[:300]

    def status(self, now: datetime | None = None) -> FeedStatus:
        now = now or datetime.now(UTC)
        fresh = (
            self.active_snapshot is not None
            and (now - self.active_snapshot.received_at).total_seconds() <= self.stale_after_seconds
        )
        active = self.active_source if fresh else None
        return FeedStatus(
            active,
            self.primary_healthy,
            active == "binance",
            self.last_success_at,
            self.last_error,
            self.recovery_count,
        )
