from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.infrastructure.market_data.source_manager import SourceManager


def snapshot(source: str, now: datetime) -> MarketSnapshot:
    rows = tuple(
        Candle(
            now - timedelta(minutes=39 - i),
            100 + i,
            102 + i,
            99 + i,
            101 + i,
            10 + i,
        )
        for i in range(40)
    )
    return MarketSnapshot(source, "BTC-USDC-PERP", now, 140.0, rows)  # type: ignore[arg-type]


def test_primary_is_selected_and_fallback_is_explicit() -> None:
    now = datetime.now(UTC)
    manager = SourceManager(recovery_confirmations=3)
    manager.accept_primary(snapshot("hyperliquid", now), now)
    assert manager.status(now).active_source == "hyperliquid"
    manager.accept_fallback(snapshot("binance", now), now)
    assert manager.status(now).active_source == "binance"


def test_failback_requires_three_consecutive_primary_checks() -> None:
    now = datetime.now(UTC)
    manager = SourceManager(recovery_confirmations=3)
    manager.accept_fallback(snapshot("binance", now), now)
    assert not manager.accept_primary(snapshot("hyperliquid", now), now)
    assert manager.status(now).active_source == "binance"
    manager.accept_fallback(snapshot("binance", now), now)
    assert not manager.accept_primary(snapshot("hyperliquid", now), now)
    manager.accept_fallback(snapshot("binance", now), now)
    assert manager.accept_primary(snapshot("hyperliquid", now), now)
    assert manager.status(now).active_source == "hyperliquid"


def test_rejects_stale_candles() -> None:
    now = datetime.now(UTC)
    with pytest.raises(ValueError):
        SourceManager().accept_primary(snapshot("hyperliquid", now - timedelta(minutes=5)), now)


def test_primary_rejects_binance_snapshot() -> None:
    now = datetime.now(UTC)
    with pytest.raises(ValueError, match="non-Hyperliquid"):
        SourceManager().accept_primary(snapshot("binance", now), now)


def test_fallback_rejects_hyperliquid_snapshot() -> None:
    now = datetime.now(UTC)
    with pytest.raises(ValueError, match="non-Binance"):
        SourceManager().accept_fallback(snapshot("hyperliquid", now), now)


def test_rejects_stale_snapshot_receipt_even_with_recent_candles() -> None:
    now = datetime.now(UTC)
    stale_snapshot = snapshot("hyperliquid", now - timedelta(seconds=21))
    with pytest.raises(ValueError, match="receipt is stale"):
        SourceManager(stale_after_seconds=20).accept_primary(stale_snapshot, now)
