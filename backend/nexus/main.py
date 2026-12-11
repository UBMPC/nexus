from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from nexus.api.v1.routes import router
from nexus.application.market_service import MarketService
from nexus.core.config import Settings
from nexus.infrastructure.market_data.binance import BinanceFallbackAdapter
from nexus.infrastructure.market_data.hyperliquid import HyperliquidAdapter
from nexus.infrastructure.persistence.database import build_database, verify_database
from nexus.infrastructure.persistence.repository import MarketRepository


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = Settings.from_env()
    engine, sessions = build_database(settings.database_url)
    await asyncio.to_thread(verify_database, engine)
    repository = MarketRepository(sessions)
    app.state.settings = settings
    app.state.repository = repository
    app.state.engine = engine
    app.state.active_account_id = await asyncio.to_thread(
        repository.get_setting, "active_account_id", settings.active_account_id
    )
    primary_adapter = HyperliquidAdapter(
        settings.hyperliquid_coin, settings.request_timeout_seconds
    )
    app.state.primary_adapter = primary_adapter
    app.state.market_service = MarketService(
        primary_adapter,
        BinanceFallbackAdapter(settings.binance_symbol, settings.request_timeout_seconds),
        candle_limit=settings.candle_limit,
        stale_after_seconds=settings.stale_after_seconds,
        repository=repository,
    )
    active_risk = await asyncio.to_thread(repository.get_risk_config, app.state.active_account_id)
    app.state.market_service.configure_risk(active_risk)
    stream_worker = asyncio.create_task(
        primary_adapter.run_stream(settings.candle_limit), name="nexus-hyperliquid-websocket"
    )
    worker = asyncio.create_task(
        app.state.market_service.run(settings.poll_seconds), name="nexus-market-poller"
    )
    try:
        yield
    finally:
        worker.cancel()
        stream_worker.cancel()
        await asyncio.gather(worker, stream_worker, return_exceptions=True)
        await asyncio.to_thread(engine.dispose)


app = FastAPI(title="UBMPC Nexus API", version="0.1.0", lifespan=lifespan)
app.include_router(router)
