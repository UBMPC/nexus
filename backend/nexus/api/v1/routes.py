from __future__ import annotations

import hmac
from dataclasses import asdict
from datetime import datetime
from time import time
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from pydantic import BaseModel, Field

from nexus.application.backtesting_service import HistoricalBacktestService
from nexus.application.market_service import MarketService
from nexus.core.auth import issue_session, verify_session
from nexus.core.config import Settings
from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.market_data import Source
from nexus.domain.risk import RiskConfig

router = APIRouter(prefix="/api/v1")


def get_service(request: Request) -> MarketService:
    service = getattr(request.app.state, "market_service", None)
    if not isinstance(service, MarketService):
        raise HTTPException(status_code=503, detail="Market service is not initialized")
    return service


def require_token(request: Request, authorization: Annotated[str | None, Header()] = None) -> None:
    settings: Settings | None = getattr(request.app.state, "settings", None)
    if settings is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication unavailable"
        )
    bearer_valid = bool(
        authorization
        and authorization.startswith("Bearer ")
        and hmac.compare_digest(authorization[7:], settings.api_token)
    )
    cookie_valid = verify_session(settings.api_token, request.cookies.get("nexus_session"))
    if not bearer_valid and not cookie_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required"
        )


def serialize_snapshot(snapshot: Any) -> dict[str, Any]:
    return {
        "instrument": snapshot.instrument,
        "source": snapshot.source,
        "received_at": snapshot.received_at.isoformat(),
        "mid_price": snapshot.mid_price,
        "best_bid": snapshot.best_bid,
        "best_ask": snapshot.best_ask,
        "bid_depth": snapshot.bid_depth,
        "ask_depth": snapshot.ask_depth,
        "book_imbalance": snapshot.book_imbalance,
        "candles": [
            {
                "timestamp": c.timestamp.isoformat(),
                "open": c.open,
                "high": c.high,
                "low": c.low,
                "close": c.close,
                "volume": c.volume,
            }
            for c in snapshot.candles
        ],
    }


class LoginPayload(BaseModel):
    password: str = Field(min_length=32, max_length=256)


@router.post("/auth/login")
def login(payload: LoginPayload, response: Response, request: Request) -> dict[str, Any]:
    settings: Settings | None = getattr(request.app.state, "settings", None)
    if settings is None or not hmac.compare_digest(payload.password, settings.api_token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    expires_at = int(time()) + 12 * 60 * 60
    response.set_cookie(
        key="nexus_session",
        value=issue_session(settings.api_token, expires_at),
        max_age=12 * 60 * 60,
        httponly=True,
        secure=True,
        samesite="strict",
        path="/api/v1",
    )
    return {"authenticated": True, "expires_at": expires_at}


@router.post("/auth/logout")
def logout(response: Response) -> dict[str, bool]:
    response.delete_cookie(
        key="nexus_session", path="/api/v1", secure=True, httponly=True, samesite="strict"
    )
    return {"authenticated": False}


@router.get("/auth/session", dependencies=[Depends(require_token)])
def auth_session() -> dict[str, bool]:
    return {"authenticated": True}


@router.get("/market/status", dependencies=[Depends(require_token)])
def market_status(
    request: Request, service: Annotated[MarketService, Depends(get_service)]
) -> dict[str, Any]:
    feed, snapshot = service.feed_status(), service.current_snapshot()
    primary_adapter = request.app.state.primary_adapter
    return {
        "instrument": snapshot.instrument if snapshot else "BTC-USDC-PERP",
        "active_source": feed.active_source,
        "persistence_healthy": service.persistence_healthy,
        "persistence_error": service.persistence_error,
        "analysis_error": service.last_analysis_error,
        "primary_healthy": feed.primary_healthy,
        "fallback_active": feed.fallback_active,
        "last_success_at": feed.last_success_at.isoformat() if feed.last_success_at else None,
        "last_error": feed.last_error,
        "last_poll_error": service.last_poll_error,
        "recovery_confirmations": feed.recovery_confirmations,
        "websocket_connected": primary_adapter.websocket_connected,
        "websocket_last_error": primary_adapter.websocket_last_error,
        "risk_configured": all(
            value is not None
            for value in (
                service.risk_config.account_id,
                service.risk_config.configured_capital,
                service.risk_config.risk_fraction,
                service.risk_config.max_notional_fraction,
            )
        ),
        "latest_price": snapshot.mid_price if snapshot else None,
        "received_at": snapshot.received_at.isoformat() if snapshot else None,
    }


@router.get("/market/snapshot", dependencies=[Depends(require_token)])
def market_snapshot(service: Annotated[MarketService, Depends(get_service)]) -> dict[str, Any]:
    snapshot = service.current_snapshot()
    if snapshot is None:
        raise HTTPException(status_code=503, detail="No fresh validated BTC snapshot is available")
    return serialize_snapshot(snapshot)


@router.get("/market/candles", dependencies=[Depends(require_token)])
def market_candles(
    request: Request,
    service: Annotated[MarketService, Depends(get_service)],
    limit: int = Query(default=500, ge=1, le=500),
) -> dict[str, Any]:
    snapshot = service.current_snapshot()
    repository = getattr(request.app.state, "repository", None)
    if snapshot is None or repository is None:
        raise HTTPException(status_code=503, detail="Market history is unavailable")
    return {
        "instrument": snapshot.instrument,
        "source": snapshot.source,
        "candles": repository.recent_candles(snapshot.instrument, snapshot.source, limit),
    }


@router.get("/signals/latest", dependencies=[Depends(require_token)])
def latest_signal(service: Annotated[MarketService, Depends(get_service)]) -> dict[str, Any]:
    signal, risk = service.latest_signal, service.latest_risk
    if (
        service.current_snapshot() is None
        or service.last_analysis_error is not None
        or signal is None
        or risk is None
    ):
        raise HTTPException(status_code=503, detail="No fresh signal analysis is available")
    return {
        "instrument": signal.instrument,
        "source": signal.source,
        "direction": signal.direction,
        "generated_at": signal.generated_at.isoformat(),
        "based_on_candle_at": signal.based_on_candle_at.isoformat(),
        "status": signal.status,
        "market_regime": signal.market_regime,
        "support": signal.support,
        "resistance": signal.resistance,
        "range_position": signal.range_position,
        "volatility_pct": signal.volatility_pct,
        "observed_price": signal.observed_price,
        "entry": signal.entry,
        "stop": signal.stop,
        "target_1": signal.target_1,
        "target_2": signal.target_2,
        "rationale": list(signal.rationale),
        "quality_score": signal.quality_score,
        "expires_at": signal.expires_at.isoformat(),
        "invalidation": signal.invalidation,
        "actionability": signal.actionability,
        "risk_approved": risk.approved,
        "risk_reason": risk.reason,
        "position_size": risk.position_size,
    }


@router.get("/signals/history", dependencies=[Depends(require_token)])
def signal_history(
    request: Request, limit: int = Query(default=50, ge=1, le=200)
) -> dict[str, Any]:
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise HTTPException(status_code=503, detail="Signal history is unavailable")
    return {
        "instrument": "BTC-USDC-PERP",
        "signals": repository.recent_signals("BTC-USDC-PERP", limit),
    }


class HistoricalBacktestPayload(BaseModel):
    source: Source
    start_at: datetime
    end_at: datetime
    fee_bps_per_side: float = Field(ge=0, le=10_000, allow_inf_nan=False)
    spread_bps_round_trip: float = Field(ge=0, le=10_000, allow_inf_nan=False)
    slippage_bps_per_side: float = Field(ge=0, le=10_000, allow_inf_nan=False)
    funding_bps_long: float = Field(ge=-10_000, le=10_000, allow_inf_nan=False)


@router.get("/backtesting/coverage", dependencies=[Depends(require_token)])
def historical_backtest_coverage(
    source: Source,
    start_at: datetime,
    end_at: datetime,
    request: Request,
    max_book_age_seconds: float = Query(default=10.0, gt=0, le=300),
) -> dict[str, Any]:
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise HTTPException(status_code=503, detail="Historical replay storage is unavailable")
    try:
        coverage = HistoricalBacktestService(repository).coverage(
            source=source,
            start_at=start_at,
            end_at=end_at,
            max_book_age_seconds=max_book_age_seconds,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return coverage


@router.post("/backtesting/run", dependencies=[Depends(require_token)])
def run_historical_backtest(
    payload: HistoricalBacktestPayload,
    request: Request,
    service: Annotated[MarketService, Depends(get_service)],
) -> dict[str, Any]:
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise HTTPException(status_code=503, detail="Historical replay storage is unavailable")
    costs = ExecutionCostModel(
        fee_bps_per_side=payload.fee_bps_per_side,
        spread_bps_round_trip=payload.spread_bps_round_trip,
        slippage_bps_per_side=payload.slippage_bps_per_side,
        funding_bps_long=payload.funding_bps_long,
    )
    try:
        run = HistoricalBacktestService(repository).run(
            source=payload.source,
            start_at=payload.start_at,
            end_at=payload.end_at,
            risk_config=service.risk_config,
            costs=costs,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    result = run.result
    return {
        "mode": "HISTORICAL_REPLAY_ONLY",
        "source": run.source,
        "requested_start_at": run.requested_start_at.isoformat(),
        "requested_end_at": run.requested_end_at.isoformat(),
        "actual_start_at": run.actual_start_at.isoformat(),
        "actual_end_at": run.actual_end_at.isoformat(),
        "candle_count": run.candle_count,
        "order_book_count": run.order_book_count,
        "risk_account_id": service.risk_config.account_id,
        "execution_costs_bps": asdict(costs),
        "data_quality": {
            "decisions": result.decisions,
            "decisions_with_book": result.decisions_with_book,
            "missing_book": result.missing_book,
            "book_coverage_pct": (
                result.decisions_with_book / result.decisions * 100.0 if result.decisions else 0.0
            ),
            "no_trade": result.no_trade,
            "risk_rejected": result.risk_rejected,
            "risk_approved": result.risk_approved,
            "suppressed_while_open": result.suppressed_while_open,
            "entry_skipped": result.entry_skipped,
            "censored": result.censored,
        },
        "summary": asdict(result.summary),
        "portfolio_summary": asdict(result.portfolio_summary),
        "portfolio_trades": [
            {
                "entry_time": trade.entry_time.isoformat(),
                "exit_time": trade.exit_time.isoformat(),
                "direction": trade.direction,
                "entry_price": trade.entry_price,
                "exit_price": trade.exit_price,
                "stop_price": trade.stop_price,
                "quantity": trade.quantity,
                "notional": trade.notional,
                "risk_amount": trade.risk_amount,
                "equity_before": trade.equity_before,
                "pnl": trade.pnl,
                "equity_after": trade.equity_after,
                "net_return_bps": trade.net_return_bps,
            }
            for trade in result.portfolio_trades
        ],
        "trades": [
            {
                "direction": trade.direction,
                "entry_time": trade.entry_time.isoformat(),
                "exit_time": trade.exit_time.isoformat(),
                "entry_price": trade.entry_price,
                "exit_price": trade.exit_price,
                "exit_reason": trade.exit_reason,
                "gross_return_bps": trade.gross_return_bps,
                "execution_cost_bps": trade.execution_cost_bps,
                "funding_cost_bps": trade.funding_cost_bps,
                "net_return_bps": trade.net_return_bps,
            }
            for trade in result.trades
        ],
        "limitations": [
            "Portfolio maximum drawdown is based on closed-trade realized equity only; intratrade unrealized drawdown is not included.",
            "Portfolio accounting compounds sequential position PnL but does not model exchange margin, liquidation, partial fills, queue position or market impact.",
            "Funding is a caller-supplied per-trade assumption, not reconstructed historical funding events.",
            "No live orders are submitted by this endpoint.",
        ],
    }


class RiskConfigPayload(BaseModel):
    account_id: str = Field(min_length=1, max_length=64)
    configured_capital: float = Field(gt=0, allow_inf_nan=False)
    risk_fraction: float = Field(gt=0, lt=1, allow_inf_nan=False)
    max_notional_fraction: float = Field(gt=0, le=1, allow_inf_nan=False)


@router.get("/risk/config", dependencies=[Depends(require_token)])
def get_risk_config(
    service: Annotated[MarketService, Depends(get_service)],
) -> dict[str, Any]:
    config = service.risk_config
    return {
        "account_id": config.account_id,
        "configured_capital": config.configured_capital,
        "risk_fraction": config.risk_fraction,
        "max_notional_fraction": config.max_notional_fraction,
        "configured": all(
            value is not None
            for value in (
                config.account_id,
                config.configured_capital,
                config.risk_fraction,
                config.max_notional_fraction,
            )
        ),
    }


@router.put("/risk/config", dependencies=[Depends(require_token)])
def put_risk_config(
    payload: RiskConfigPayload,
    request: Request,
    service: Annotated[MarketService, Depends(get_service)],
) -> dict[str, Any]:
    account_id = payload.account_id.strip()
    if not account_id:
        raise HTTPException(status_code=422, detail="Account ID cannot be blank")
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise HTTPException(status_code=503, detail="Risk configuration storage is unavailable")
    config = RiskConfig(
        account_id=account_id,
        configured_capital=payload.configured_capital,
        risk_fraction=payload.risk_fraction,
        max_notional_fraction=payload.max_notional_fraction,
    )
    repository.save_risk_config(config)
    repository.save_setting("active_account_id", account_id)
    service.configure_risk(config)
    request.app.state.active_account_id = account_id
    return {"status": "saved", "account_id": account_id, "risk_veto": "recalculated"}


@router.get("/paper-trading", dependencies=[Depends(require_token)])
def paper_trading(
    request: Request,
    limit: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:
    repository = getattr(request.app.state, "repository", None)
    if repository is None:
        raise HTTPException(status_code=503, detail="Paper-trading storage is unavailable")
    return {
        "account_id": request.app.state.active_account_id,
        "summary": repository.paper_performance(request.app.state.active_account_id),
        "trades": repository.recent_paper_trades(limit, request.app.state.active_account_id),
        "execution_mode": "SIMULATED_ONLY",
        "assumptions": [
            "One open or suspended paper position at a time.",
            "Only risk-approved ACTIVE signals create simulated positions.",
            "Completed one-minute candles determine exits; stop-loss wins if stop and target are both touched in one candle.",
            "Gross PnL excludes fees, funding and slippage.",
            "A venue change suspends a trade; prices from different venues are never mixed to close it.",
        ],
    }


@router.get("/health/live")
def live() -> dict[str, str]:
    return {"status": "alive"}


@router.get("/health/ready")
def ready(service: Annotated[MarketService, Depends(get_service)]) -> dict[str, Any]:
    feed = service.feed_status()
    if feed.active_source is None:
        raise HTTPException(status_code=503, detail="No fresh validated BTC market-data source")
    if not service.persistence_healthy:
        raise HTTPException(status_code=503, detail="BTC market persistence is not healthy")
    if service.last_analysis_error is not None:
        raise HTTPException(status_code=503, detail="BTC signal analysis is not healthy")
    return {"status": "ready", "active_source": feed.active_source, "persistence": "healthy"}
