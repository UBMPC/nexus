from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.indicators import IndicatorSet
from nexus.domain.market_data import Candle, MarketSnapshot, Source
from nexus.domain.production_replay import (
    HistoricalOrderBookSnapshot,
    replay_production_signal_series,
)
from nexus.domain.risk import RiskConfig, RiskDecision


def candles(count: int) -> tuple[Candle, ...]:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    return tuple(
        Candle(
            start + timedelta(minutes=index),
            100.0,
            101.0,
            99.0,
            100.0,
            10.0,
        )
        for index in range(count)
    )


def books(
    source: Source,
    candle_rows: tuple[Candle, ...],
) -> tuple[HistoricalOrderBookSnapshot, ...]:
    return tuple(
        HistoricalOrderBookSnapshot(
            source=source,
            timestamp=candle.timestamp + timedelta(minutes=1),
            best_bid=99.99,
            best_ask=100.01,
            bid_depth=10.0,
            ask_depth=10.0,
        )
        for candle in candle_rows
    )


def test_production_replay_uses_real_indicators_and_reports_book_coverage() -> None:
    candle_rows = candles(337)
    result = replay_production_signal_series(
        candle_rows,
        books("hyperliquid", candle_rows),
        source="hyperliquid",
        risk_config=RiskConfig(),
        costs=ExecutionCostModel(2.0, 1.0, 1.0),
    )

    assert result.source == "hyperliquid"
    assert result.decisions == 7
    assert result.decisions_with_book == 7
    assert result.missing_book == 0
    assert result.no_trade == 7
    assert result.risk_rejected == 0
    assert result.trades == ()


def test_production_replay_fails_closed_on_missing_fresh_order_book() -> None:
    candle_rows = candles(337)
    result = replay_production_signal_series(
        candle_rows,
        (books("hyperliquid", candle_rows)[0],),
        source="hyperliquid",
        risk_config=RiskConfig(),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
    )

    assert result.decisions == 7
    assert result.decisions_with_book == 0
    assert result.missing_book == 7
    assert result.no_trade == 0


def test_production_replay_rejects_cross_venue_book_data() -> None:
    candle_rows = candles(337)
    with pytest.raises(ValueError, match="does not match candle dataset venue"):
        replay_production_signal_series(
            candle_rows,
            books("binance", candle_rows),
            source="hyperliquid",
            risk_config=RiskConfig(),
            costs=ExecutionCostModel(0.0, 0.0, 0.0),
        )


def test_production_replay_preserves_historical_book_observation_timestamp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from nexus.domain.signals import TradingSignal, generate_signal

    candle_rows = candles(337)
    book_rows = tuple(
        HistoricalOrderBookSnapshot(
            source="hyperliquid",
            timestamp=candle.timestamp + timedelta(seconds=58),
            best_bid=99.99,
            best_ask=100.01,
            bid_depth=10.0,
            ask_depth=10.0,
        )
        for candle in candle_rows
    )
    observed_snapshots: list[MarketSnapshot] = []

    def capture_snapshot(snapshot: MarketSnapshot, indicators: IndicatorSet) -> TradingSignal:
        observed_snapshots.append(snapshot)
        return generate_signal(snapshot, indicators)

    monkeypatch.setattr("nexus.domain.production_replay.generate_signal", capture_snapshot)
    replay_production_signal_series(
        candle_rows,
        book_rows,
        source="hyperliquid",
        risk_config=RiskConfig(),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
    )

    assert observed_snapshots
    first = observed_snapshots[0]
    assert first.book_observed_at == book_rows[329].timestamp
    assert first.received_at == candle_rows[329].timestamp + timedelta(minutes=1)
    assert (first.received_at - first.book_observed_at).total_seconds() == 2


def test_production_replay_does_not_use_future_order_book_observation() -> None:
    candle_rows = candles(337)
    future_book = HistoricalOrderBookSnapshot(
        source="hyperliquid",
        timestamp=candle_rows[330].timestamp + timedelta(minutes=1),
        best_bid=99.99,
        best_ask=100.01,
        bid_depth=10.0,
        ask_depth=10.0,
    )
    result = replay_production_signal_series(
        candle_rows,
        (future_book,),
        source="hyperliquid",
        risk_config=RiskConfig(),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
    )

    assert result.missing_book > 0
    assert result.decisions_with_book < result.decisions


def test_production_replay_counts_only_evaluated_decisions_and_executes_risk_approved_setups(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from nexus.domain.risk import evaluate_risk
    from nexus.domain.signals import TradingSignal

    candle_rows_list = list(candles(337))
    final = candle_rows_list[-1]
    candle_rows_list[-1] = Candle(
        timestamp=final.timestamp,
        open=100.0,
        high=100.5,
        low=99.5,
        close=100.0,
        volume=10.0,
    )
    candle_rows = tuple(candle_rows_list)
    observed_capital: list[float | None] = []

    def capture_risk(signal: TradingSignal, config: RiskConfig) -> RiskDecision:
        observed_capital.append(config.configured_capital)
        return evaluate_risk(signal, config)

    monkeypatch.setattr("nexus.domain.production_replay.evaluate_risk", capture_risk)

    def directional_signal(snapshot: MarketSnapshot, _indicators: IndicatorSet) -> TradingSignal:
        timestamp = snapshot.candles[-1].timestamp
        return TradingSignal(
            instrument=snapshot.instrument,
            source=snapshot.source,
            direction="LONG",
            generated_at=snapshot.received_at,
            based_on_candle_at=timestamp,
            observed_price=snapshot.mid_price,
            entry=snapshot.mid_price,
            stop=snapshot.mid_price - 1.0,
            target_1=snapshot.mid_price + 1.0,
            target_2=snapshot.mid_price + 2.0,
            rationale=("test directional hypothesis",),
            quality_score=50,
            expires_at=timestamp + timedelta(minutes=6),
            invalidation="test",
            actionability="REQUIRES_RISK_APPROVAL",
            market_regime="TRENDING_UP",
            support=snapshot.mid_price - 2.0,
            resistance=snapshot.mid_price + 2.0,
            range_position=0.5,
            volatility_pct=0.01,
        )

    monkeypatch.setattr("nexus.domain.production_replay.generate_signal", directional_signal)
    result = replay_production_signal_series(
        candle_rows,
        books("hyperliquid", candle_rows),
        source="hyperliquid",
        risk_config=RiskConfig("main", 10_000.0, 0.01, 0.2),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
    )

    assert result.decisions == 4
    assert result.suppressed_while_open == 3
    assert result.decisions_with_book == 4
    assert result.risk_approved == 4
    assert result.entry_skipped == 0
    assert result.censored == 1
    assert len(result.trades) == 3
    assert all(trade.exit_reason == "STOP" for trade in result.trades)
    assert result.portfolio_summary.initial_equity == 10_000.0
    assert result.portfolio_summary.trade_count == 3
    assert result.portfolio_trades[0].notional == pytest.approx(2_000.0)
    assert result.portfolio_trades[0].risk_amount == pytest.approx(20.0)
    assert result.portfolio_trades[1].equity_before < result.portfolio_trades[0].equity_before
    assert observed_capital == pytest.approx([10_000.0, 9_980.0, 9_960.04, 9_940.11992])


def test_production_replay_applies_manual_risk_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from nexus.domain.signals import TradingSignal

    candle_rows = candles(337)

    def directional_signal(snapshot: MarketSnapshot, _indicators: IndicatorSet) -> TradingSignal:
        timestamp = snapshot.candles[-1].timestamp
        return TradingSignal(
            instrument=snapshot.instrument,
            source=snapshot.source,
            direction="LONG",
            generated_at=snapshot.received_at,
            based_on_candle_at=timestamp,
            observed_price=snapshot.mid_price,
            entry=snapshot.mid_price,
            stop=snapshot.mid_price - 1.0,
            target_1=snapshot.mid_price + 1.0,
            target_2=snapshot.mid_price + 2.0,
            rationale=("test directional hypothesis",),
            quality_score=50,
            expires_at=timestamp + timedelta(minutes=6),
            invalidation="test",
            actionability="REQUIRES_RISK_APPROVAL",
            market_regime="TRENDING_UP",
            support=snapshot.mid_price - 2.0,
            resistance=snapshot.mid_price + 2.0,
            range_position=0.5,
            volatility_pct=0.01,
        )

    monkeypatch.setattr("nexus.domain.production_replay.generate_signal", directional_signal)
    result = replay_production_signal_series(
        candle_rows,
        books("hyperliquid", candle_rows),
        source="hyperliquid",
        risk_config=RiskConfig(),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
    )

    assert result.risk_rejected == result.decisions_with_book
    assert result.risk_approved == 0
    assert result.trades == ()
