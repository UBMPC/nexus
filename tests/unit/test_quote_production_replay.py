from datetime import UTC, datetime, timedelta

import pytest

from nexus.domain.indicators import IndicatorSet
from nexus.domain.backtesting import ExecutionCostModel
from nexus.domain.market_data import Candle, MarketSnapshot
from nexus.domain.quote_execution import HistoricalQuote
from nexus.domain.quote_production_replay import replay_production_quote_signal_series
from nexus.domain.risk import RiskConfig
from nexus.domain.signals import TradingSignal


def test_quote_replay_integrates_real_signal_risk_and_portfolio_pipeline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    candles = tuple(
        Candle(
            timestamp=start + timedelta(minutes=index),
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
            volume=10.0,
        )
        for index in range(337)
    )
    quotes = tuple(
        HistoricalQuote(
            source="hyperliquid",
            observed_at=candle.timestamp,
            best_bid=98.5 if index % 2 else 100.0,
            best_ask=98.6 if index % 2 else 100.01,
            bid_depth=5.0,
            ask_depth=5.0,
        )
        for index, candle in enumerate(candles)
    )

    def directional_signal(
        snapshot: MarketSnapshot, _indicators: IndicatorSet
    ) -> TradingSignal:
        return TradingSignal(
            instrument=snapshot.instrument,
            source=snapshot.source,
            direction="LONG",
            generated_at=snapshot.received_at,
            based_on_candle_at=snapshot.candles[-1].timestamp,
            observed_price=snapshot.mid_price,
            entry=snapshot.mid_price,
            stop=snapshot.mid_price - 1.0,
            target_1=snapshot.mid_price + 1.0,
            target_2=snapshot.mid_price + 2.0,
            rationale=("integration test",),
            quality_score=50,
            expires_at=snapshot.candles[-1].timestamp + timedelta(minutes=6),
            invalidation="test",
            actionability="REQUIRES_RISK_APPROVAL",
            market_regime="TRENDING_UP",
            support=snapshot.mid_price - 2.0,
            resistance=snapshot.mid_price + 2.0,
            range_position=0.5,
            volatility_pct=0.01,
        )

    monkeypatch.setattr(
        "nexus.domain.quote_production_replay.generate_signal",
        directional_signal,
    )
    result = replay_production_quote_signal_series(
        candles,
        quotes,
        source="hyperliquid",
        risk_config=RiskConfig("main", 10_000.0, 0.01, 0.2),
        costs=ExecutionCostModel(0.0, 0.0, 0.0),
        order_latency=timedelta(0),
        max_quote_age=timedelta(minutes=5),
    )

    assert result.decisions == 4
    assert result.decisions_with_book == 4
    assert result.risk_approved == 4
    assert result.suppressed_while_open == 3
    assert result.censored == 1
    assert result.entry_skipped == 0
    assert len(result.trades) == 3
    assert all(trade.exit_reason == "STOP" for trade in result.trades)
    assert result.portfolio_summary.trade_count == 3
    assert result.portfolio_trades[0].notional == pytest.approx(2_000.0)


def test_quote_replay_rejects_static_funding_assumptions() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(ValueError, match="event-specific funding"):
        replay_production_quote_signal_series(
            (),
            (),
            source="hyperliquid",
            risk_config=RiskConfig(),
            costs=ExecutionCostModel(0.0, 0.0, 0.0, funding_bps_long=1.0),
            order_latency=timedelta(0),
            max_quote_age=timedelta(seconds=5),
        )
