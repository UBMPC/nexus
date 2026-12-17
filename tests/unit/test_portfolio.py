from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.backtesting import BacktestTrade
from nexus.domain.portfolio import PortfolioTradeInput, simulate_sequential_portfolio


def trade(minute: int, net_bps: float, direction: str = "LONG") -> BacktestTrade:
    entry = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(minutes=minute)
    return BacktestTrade(
        direction=direction,
        entry_time=entry,
        exit_time=entry + timedelta(minutes=1),
        entry_price=100.0,
        exit_price=101.0 if net_bps > 0 else 99.0,
        exit_reason="TEST",
        gross_return_bps=net_bps,
        execution_cost_bps=0.0,
        funding_cost_bps=0.0,
        net_return_bps=net_bps,
    )


def test_portfolio_sizes_from_current_equity_and_compounds_returns() -> None:
    rows, summary = simulate_sequential_portfolio(
        (
            PortfolioTradeInput(trade(0, 100.0), 98.0),
            PortfolioTradeInput(trade(2, 100.0), 98.0),
        ),
        initial_equity=10_000.0,
        risk_fraction=0.01,
        max_notional_fraction=0.2,
    )

    assert len(rows) == 2
    assert rows[0].notional == pytest.approx(2_000.0)
    assert rows[0].risk_amount == pytest.approx(40.0)
    assert rows[0].pnl == pytest.approx(20.0)
    assert rows[1].equity_before == pytest.approx(10_020.0)
    assert rows[1].notional == pytest.approx(2_004.0)
    assert summary.final_equity == pytest.approx(10_040.04)
    assert summary.net_return_pct == pytest.approx(0.4004)


def test_portfolio_respects_risk_budget_when_stop_is_tight() -> None:
    rows, _ = simulate_sequential_portfolio(
        (PortfolioTradeInput(trade(0, -200.0), 99.0),),
        initial_equity=10_000.0,
        risk_fraction=0.01,
        max_notional_fraction=1.0,
    )

    assert rows[0].risk_amount == pytest.approx(100.0)
    assert rows[0].notional == pytest.approx(10_000.0)


def test_portfolio_calculates_percentage_drawdown_from_equity_peak() -> None:
    rows, summary = simulate_sequential_portfolio(
        (
            PortfolioTradeInput(trade(0, 100.0), 98.0),
            PortfolioTradeInput(trade(2, -200.0), 98.0),
        ),
        initial_equity=10_000.0,
        risk_fraction=0.01,
        max_notional_fraction=0.2,
    )

    assert rows[1].equity_before == pytest.approx(10_020.0)
    assert summary.max_drawdown_pct == pytest.approx(0.4)
    assert summary.final_equity == pytest.approx(9_979.92)


def test_portfolio_stops_opening_positions_after_equity_is_depleted() -> None:
    rows, summary = simulate_sequential_portfolio(
        (
            PortfolioTradeInput(trade(0, -30_000.0), 98.0),
            PortfolioTradeInput(trade(2, 100.0), 98.0),
        ),
        initial_equity=10_000.0,
        risk_fraction=0.01,
        max_notional_fraction=1.0,
    )

    assert len(rows) == 1
    assert summary.bankrupt is True
    assert summary.final_equity < 0


@pytest.mark.parametrize(
    ("initial_equity", "risk_fraction", "max_notional_fraction"),
    (
        (0.0, 0.01, 0.2),
        (10_000.0, 0.0, 0.2),
        (10_000.0, 0.01, 0.0),
        (float("inf"), 0.01, 0.2),
    ),
)
def test_portfolio_rejects_invalid_capital_or_limits(
    initial_equity: float,
    risk_fraction: float,
    max_notional_fraction: float,
) -> None:
    with pytest.raises(ValueError):
        simulate_sequential_portfolio(
            (),
            initial_equity=initial_equity,
            risk_fraction=risk_fraction,
            max_notional_fraction=max_notional_fraction,
        )


def test_portfolio_sizing_uses_actual_fill_price_not_signal_reference_price() -> None:
    actual_fill = replace(trade(0, 100.0), entry_price=110.0, exit_price=111.1)
    rows, _ = simulate_sequential_portfolio(
        (PortfolioTradeInput(actual_fill, 108.0),),
        initial_equity=10_000.0,
        risk_fraction=0.01,
        max_notional_fraction=0.2,
    )

    assert rows[0].entry_price == 110.0
    assert rows[0].notional == pytest.approx(2_000.0)
    assert rows[0].quantity == pytest.approx(2_000.0 / 110.0)
    assert rows[0].risk_amount == pytest.approx((2_000.0 / 110.0) * 2.0)


def test_portfolio_rejects_stop_on_wrong_side_of_actual_fill() -> None:
    with pytest.raises(ValueError, match="stop must remain"):
        simulate_sequential_portfolio(
            (PortfolioTradeInput(trade(0, 100.0), 101.0),),
            initial_equity=10_000.0,
            risk_fraction=0.01,
            max_notional_fraction=0.2,
        )
