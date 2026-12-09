from dataclasses import replace
from datetime import UTC, datetime, timedelta

from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import TradingSignal


def sample_signal() -> TradingSignal:
    now = datetime.now(UTC)
    return TradingSignal(
        instrument="BTC-USDC-PERP",
        source="hyperliquid",
        direction="LONG",
        generated_at=now,
        based_on_candle_at=now,
        observed_price=100.0,
        entry=100.0,
        stop=95.0,
        target_1=105.0,
        target_2=110.0,
        rationale=("test",),
        quality_score=80,
        expires_at=now + timedelta(minutes=5),
        invalidation="stop",
        actionability="REQUIRES_RISK_APPROVAL",
        status="ACTIVE",
        market_regime="TRENDING_UP",
        support=90.0,
        resistance=110.0,
        range_position=0.5,
        volatility_pct=0.01,
    )


def test_risk_fails_closed_without_manual_account_configuration() -> None:
    result = evaluate_risk(sample_signal(), RiskConfig())
    assert not result.approved and result.position_size is None


def test_position_size_obeys_stop_and_notional_caps() -> None:
    result = evaluate_risk(sample_signal(), RiskConfig("main", 10_000, 0.01, 0.2))
    assert result.approved and result.position_size == 20.0 and result.risk_amount == 100.0


def test_inactive_signal_can_never_pass_risk_veto() -> None:
    inactive = replace(sample_signal(), status="INVALIDATED")
    config = RiskConfig("main", 10_000.0, 0.01, 0.2)

    result = evaluate_risk(inactive, config)

    assert not result.approved
    assert result.position_size is None
    assert "INVALIDATED" in result.reason
