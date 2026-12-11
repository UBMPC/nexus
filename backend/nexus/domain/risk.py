from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from nexus.domain.signals import TradingSignal


@dataclass(frozen=True, slots=True)
class RiskConfig:
    account_id: str | None = None
    configured_capital: float | None = None
    risk_fraction: float | None = None
    max_notional_fraction: float | None = None


@dataclass(frozen=True, slots=True)
class RiskDecision:
    approved: bool
    reason: str
    position_size: float | None
    risk_amount: float | None


def evaluate_risk(signal: TradingSignal, config: RiskConfig) -> RiskDecision:
    if signal.status != "ACTIVE":
        return RiskDecision(False, f"Signal status is {signal.status}", None, None)
    if signal.direction == "NO_TRADE" or signal.entry is None or signal.stop is None:
        return RiskDecision(False, "No actionable directional setup", None, None)
    if (
        not config.account_id
        or config.configured_capital is None
        or config.risk_fraction is None
        or config.max_notional_fraction is None
    ):
        return RiskDecision(
            False,
            "Risk configuration is incomplete; configure selected account and capital manually",
            None,
            None,
        )
    if not all(
        isfinite(value)
        for value in (
            config.configured_capital,
            config.risk_fraction,
            config.max_notional_fraction,
        )
    ):
        return RiskDecision(False, "Risk configuration contains a non-finite value", None, None)
    if (
        config.configured_capital <= 0
        or not 0 < config.risk_fraction < 1
        or not 0 < config.max_notional_fraction <= 1
    ):
        return RiskDecision(False, "Risk configuration is outside permitted bounds", None, None)
    distance = abs(signal.entry - signal.stop)
    if distance <= 0:
        return RiskDecision(False, "Stop distance is invalid", None, None)
    risk_amount = config.configured_capital * config.risk_fraction
    size = min(
        risk_amount / distance,
        (config.configured_capital * config.max_notional_fraction) / signal.entry,
    )
    if size <= 0:
        return RiskDecision(False, "Calculated position size is not positive", None, None)
    return RiskDecision(True, "Approved by configured risk limits", size, size * distance)
