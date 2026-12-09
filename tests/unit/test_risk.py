from datetime import UTC, datetime

from nexus.domain.risk import RiskConfig, evaluate_risk
from nexus.domain.signals import TradingSignal


def sample_signal() -> TradingSignal:
    now = datetime.now(UTC)
    return TradingSignal(
        "BTC-USDC-PERP",
        "hyperliquid",
        "LONG",
        now,
        100.0,
        100.0,
        95.0,
        105.0,
        110.0,
        ("test",),
        80,
        now,
        "stop",
        "REQUIRES_RISK_APPROVAL",
    )


def test_risk_fails_closed_without_manual_account_configuration() -> None:
    result = evaluate_risk(sample_signal(), RiskConfig())
    assert not result.approved and result.position_size is None


def test_position_size_obeys_stop_and_notional_caps() -> None:
    result = evaluate_risk(sample_signal(), RiskConfig("main", 10_000, 0.01, 0.2))
    assert result.approved and result.position_size == 20.0 and result.risk_amount == 100.0
