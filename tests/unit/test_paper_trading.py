from datetime import UTC, datetime

import pytest

from nexus.domain.market_data import Candle
from nexus.domain.paper_trading import gross_pnl, resolve_paper_exit


def candle(*, high: float, low: float) -> Candle:
    return Candle(datetime.now(UTC), 100.0, high, low, 100.0, 1.0)


def test_long_paper_trade_closes_at_take_profit() -> None:
    result = resolve_paper_exit("LONG", candle(high=105.0, low=99.0), 95.0, 104.0)
    assert result is not None
    assert result.price == 104.0
    assert result.reason == "TAKE_PROFIT_1"
    assert gross_pnl("LONG", 100.0, result.price, 2.0) == 8.0


def test_short_paper_trade_closes_at_stop_loss() -> None:
    result = resolve_paper_exit("SHORT", candle(high=105.0, low=98.0), 104.0, 96.0)
    assert result is not None
    assert result.price == 104.0
    assert result.reason == "STOP_LOSS"
    assert gross_pnl("SHORT", 100.0, result.price, 2.0) == -8.0


def test_stop_wins_if_stop_and_target_are_hit_in_same_candle() -> None:
    result = resolve_paper_exit("LONG", candle(high=106.0, low=94.0), 95.0, 105.0)
    assert result is not None
    assert result.reason == "STOP_LOSS"
    assert result.price == 95.0


def test_paper_trade_exit_rejects_non_directional_signal() -> None:
    with pytest.raises(ValueError, match="LONG or SHORT"):
        resolve_paper_exit("NO_TRADE", candle(high=105.0, low=95.0), 96.0, 104.0)
