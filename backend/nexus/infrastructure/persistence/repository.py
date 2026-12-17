from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any, cast

from sqlalchemy import desc, select
from sqlalchemy.orm import Session, sessionmaker

from nexus.domain.funding import FundingEvent, FundingPriceBasis
from nexus.domain.market_data import INSTRUMENT, Candle, MarketSnapshot, Source
from nexus.domain.paper_trading import eligible_for_paper_trade, gross_pnl, resolve_paper_exit
from nexus.domain.production_replay import HistoricalOrderBookSnapshot
from nexus.domain.quote_execution import HistoricalQuote
from nexus.domain.risk import RiskConfig, RiskDecision
from nexus.domain.signals import TradingSignal
from nexus.infrastructure.persistence.models import (
    CandleRecord,
    FundingEventRecord,
    MarketQuoteRecord,
    PaperTradeRecord,
    RiskConfigRecord,
    SignalRecord,
    SystemSettingRecord,
)


class MarketRepository:
    def __init__(self, sessions: sessionmaker[Session]) -> None:
        self.sessions = sessions

    def save_snapshot(
        self, snapshot: MarketSnapshot, signal: TradingSignal, risk: RiskDecision
    ) -> None:
        with self.sessions() as session:
            candle_times = [candle.timestamp for candle in snapshot.candles]
            existing_times = session.scalars(
                select(CandleRecord.candle_time).where(
                    CandleRecord.instrument == snapshot.instrument,
                    CandleRecord.source == snapshot.source,
                    CandleRecord.interval == "1m",
                    CandleRecord.candle_time.in_(candle_times),
                )
            ).all()
            existing = {
                value.replace(tzinfo=UTC) if value.tzinfo is None else value
                for value in existing_times
            }
            for candle in snapshot.candles:
                if candle.timestamp in existing:
                    continue
                identity = (
                    f"{snapshot.instrument}|{snapshot.source}|1m|{candle.timestamp.isoformat()}"
                )
                candle_id = hashlib.sha256(identity.encode()).hexdigest()
                session.add(
                    CandleRecord(
                        id=candle_id,
                        instrument=snapshot.instrument,
                        source=snapshot.source,
                        interval="1m",
                        candle_time=candle.timestamp,
                        open=candle.open,
                        high=candle.high,
                        low=candle.low,
                        close=candle.close,
                        volume=candle.volume,
                        received_at=snapshot.received_at,
                    )
                )
            candle_time = signal.based_on_candle_at
            signal_identity = f"{snapshot.instrument}|{snapshot.source}|{candle_time.isoformat()}"
            signal_id = hashlib.sha256(signal_identity.encode()).hexdigest()
            session.merge(
                SignalRecord(
                    id=signal_id,
                    instrument=signal.instrument,
                    source=signal.source,
                    direction=signal.direction,
                    generated_at=signal.generated_at,
                    based_on_candle_at=candle_time,
                    observed_price=signal.observed_price,
                    entry=signal.entry,
                    stop=signal.stop,
                    target_1=signal.target_1,
                    target_2=signal.target_2,
                    rationale=list(signal.rationale),
                    quality_score=signal.quality_score,
                    expires_at=signal.expires_at,
                    invalidation=signal.invalidation,
                    actionability=signal.actionability,
                    status=signal.status,
                    market_regime=signal.market_regime,
                    support=signal.support,
                    resistance=signal.resistance,
                    range_position=signal.range_position,
                    volatility_pct=signal.volatility_pct,
                    risk_approved=risk.approved,
                    risk_reason=risk.reason,
                    position_size=risk.position_size,
                )
            )
            session.commit()

    def get_setting(self, key: str, default: str) -> str:
        with self.sessions() as session:
            row = session.get(SystemSettingRecord, key)
        return row.value if row is not None else default

    def save_setting(self, key: str, value: str) -> None:
        with self.sessions() as session:
            session.merge(
                SystemSettingRecord(
                    key=key,
                    value=value,
                    updated_at=datetime.now(UTC),
                )
            )
            session.commit()

    def save_risk_config(self, config: RiskConfig) -> None:
        if (
            not config.account_id
            or config.configured_capital is None
            or config.risk_fraction is None
            or config.max_notional_fraction is None
        ):
            raise ValueError("Complete manual risk configuration is required")
        with self.sessions() as session:
            session.merge(
                RiskConfigRecord(
                    account_id=config.account_id,
                    configured_capital=config.configured_capital,
                    risk_fraction=config.risk_fraction,
                    max_notional_fraction=config.max_notional_fraction,
                    updated_at=datetime.now(UTC),
                )
            )
            session.commit()

    def get_risk_config(self, account_id: str) -> RiskConfig:
        with self.sessions() as session:
            row = session.get(RiskConfigRecord, account_id)
        if row is None:
            return RiskConfig(account_id=account_id)
        return RiskConfig(
            account_id=row.account_id,
            configured_capital=row.configured_capital,
            risk_fraction=row.risk_fraction,
            max_notional_fraction=row.max_notional_fraction,
        )

    def save_quote(self, snapshot: MarketSnapshot) -> None:
        if (
            snapshot.best_bid is None
            or snapshot.best_ask is None
            or snapshot.bid_depth is None
            or snapshot.ask_depth is None
        ):
            raise ValueError("Validated order-book data is required for quote persistence")
        observed_at = snapshot.book_observed_at
        identity = f"{snapshot.instrument}|{snapshot.source}|{observed_at.isoformat()}"
        quote_id = hashlib.sha256(identity.encode()).hexdigest()
        with self.sessions() as session:
            session.merge(
                MarketQuoteRecord(
                    id=quote_id,
                    instrument=snapshot.instrument,
                    source=snapshot.source,
                    received_at=snapshot.received_at,
                    book_received_at=snapshot.book_received_at,
                    mid_price=snapshot.mid_price,
                    best_bid=snapshot.best_bid,
                    best_ask=snapshot.best_ask,
                    bid_depth=snapshot.bid_depth,
                    ask_depth=snapshot.ask_depth,
                )
            )
            session.commit()

    def save_funding_events(self, events: tuple[FundingEvent, ...]) -> None:
        for event in events:
            event.validate()
        with self.sessions() as session:
            for event in events:
                identity = f"{event.instrument}|{event.source}|{event.timestamp.isoformat()}"
                event_id = hashlib.sha256(identity.encode()).hexdigest()
                session.merge(
                    FundingEventRecord(
                        id=event_id,
                        instrument=event.instrument,
                        source=event.source,
                        funding_time=event.timestamp,
                        funding_rate=event.funding_rate,
                        reference_price=event.reference_price,
                        price_basis=event.price_basis,
                        rate_type=event.rate_type,
                        retrieved_at=event.retrieved_at,
                        raw_payload=event.raw_payload,
                    )
                )
            session.commit()

    def historical_funding_events(
        self,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        *,
        limit: int = 10_000,
    ) -> tuple[FundingEvent, ...]:
        if start_at.utcoffset() is None or end_at.utcoffset() is None or start_at >= end_at:
            raise ValueError("Historical funding bounds must be aware and increasing")
        if not 1 <= limit <= 500_000:
            raise ValueError("Historical funding event limit is outside permitted bounds")
        start_utc, end_utc = start_at.astimezone(UTC), end_at.astimezone(UTC)
        with self.sessions() as session:
            rows = session.scalars(
                select(FundingEventRecord)
                .where(
                    FundingEventRecord.instrument == INSTRUMENT,
                    FundingEventRecord.source == source,
                    FundingEventRecord.funding_time >= start_utc,
                    FundingEventRecord.funding_time < end_utc,
                )
                .order_by(FundingEventRecord.funding_time)
                .limit(limit + 1)
            ).all()
        if len(rows) > limit:
            raise ValueError("Historical funding event limit exceeded; narrow the interval")

        def as_utc(value: datetime) -> datetime:
            return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)

        events = tuple(
            FundingEvent(
                source=cast(Source, row.source),
                instrument=row.instrument,
                timestamp=as_utc(row.funding_time),
                funding_rate=row.funding_rate,
                reference_price=row.reference_price,
                price_basis=cast(FundingPriceBasis | None, row.price_basis),
                retrieved_at=as_utc(row.retrieved_at),
                rate_type=row.rate_type,
                raw_payload=row.raw_payload,
            )
            for row in rows
        )
        for event in events:
            event.validate()
        return events

    def save_signal_state(self, signal: TradingSignal, risk: RiskDecision) -> None:
        identity = f"{signal.instrument}|{signal.source}|{signal.based_on_candle_at.isoformat()}"
        signal_id = hashlib.sha256(identity.encode()).hexdigest()
        with self.sessions() as session:
            row = session.get(SignalRecord, signal_id)
            if row is not None:
                row.status = signal.status
                row.actionability = signal.actionability
                row.risk_approved = risk.approved
                row.risk_reason = risk.reason
                row.position_size = risk.position_size
                session.commit()

    def create_paper_trade(
        self, signal: TradingSignal, risk: RiskDecision, account_id: str
    ) -> None:
        quantity = risk.position_size
        if (
            not account_id
            or not eligible_for_paper_trade(signal, risk.approved, quantity)
            or quantity is None
        ):
            return
        if signal.entry is None or signal.stop is None or signal.target_1 is None:
            return
        signal_identity = (
            f"{signal.instrument}|{signal.source}|{signal.based_on_candle_at.isoformat()}"
        )
        signal_id = hashlib.sha256(signal_identity.encode()).hexdigest()
        trade_id = hashlib.sha256(f"{account_id}|{signal_identity}".encode()).hexdigest()
        with self.sessions() as session:
            if session.get(PaperTradeRecord, trade_id) is not None:
                return
            open_trade = session.scalar(
                select(PaperTradeRecord.id)
                .where(
                    PaperTradeRecord.instrument == signal.instrument,
                    PaperTradeRecord.account_id == account_id,
                    PaperTradeRecord.status.in_(("OPEN", "SUSPENDED")),
                )
                .limit(1)
            )
            if open_trade is not None:
                return
            session.add(
                PaperTradeRecord(
                    id=trade_id,
                    instrument=signal.instrument,
                    source=signal.source,
                    signal_id=signal_id,
                    account_id=account_id,
                    direction=signal.direction,
                    status="OPEN",
                    entry_price=signal.entry,
                    stop_price=signal.stop,
                    target_price=signal.target_1,
                    quantity=quantity,
                    based_on_candle_at=signal.based_on_candle_at,
                    opened_at=signal.generated_at,
                )
            )
            session.commit()

    def suspend_open_paper_trades(self, instrument: str) -> None:
        with self.sessions() as session:
            session.query(PaperTradeRecord).filter(
                PaperTradeRecord.instrument == instrument,
                PaperTradeRecord.status == "OPEN",
            ).update({"status": "SUSPENDED"}, synchronize_session=False)
            session.commit()

    def update_paper_trades(self, snapshot: MarketSnapshot) -> None:
        with self.sessions() as session:
            rows = session.scalars(
                select(PaperTradeRecord).where(
                    PaperTradeRecord.instrument == snapshot.instrument,
                    PaperTradeRecord.status.in_(("OPEN", "SUSPENDED")),
                )
            ).all()
            for row in rows:
                if row.source != snapshot.source:
                    row.status = "SUSPENDED"
                    continue
                row.status = "OPEN"
                for candle in snapshot.candles:
                    if candle.timestamp <= row.based_on_candle_at:
                        continue
                    exit_result = resolve_paper_exit(
                        row.direction, candle, row.stop_price, row.target_price
                    )
                    if exit_result is None:
                        continue
                    row.status = "CLOSED"
                    row.closed_at = candle.timestamp
                    row.exit_price = exit_result.price
                    row.exit_reason = exit_result.reason
                    row.gross_pnl = gross_pnl(
                        row.direction, row.entry_price, exit_result.price, row.quantity
                    )
                    break
            session.commit()

    def recent_paper_trades(
        self, limit: int = 100, account_id: str | None = None
    ) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500:
            raise ValueError("Paper trade limit must be between 1 and 500")
        with self.sessions() as session:
            statement = select(PaperTradeRecord).order_by(desc(PaperTradeRecord.opened_at))
            if account_id is not None:
                statement = statement.where(PaperTradeRecord.account_id == account_id)
            rows = session.scalars(statement.limit(limit)).all()
        return [
            {
                "id": row.id,
                "account_id": row.account_id,
                "instrument": row.instrument,
                "source": row.source,
                "direction": row.direction,
                "status": row.status,
                "entry_price": row.entry_price,
                "stop_price": row.stop_price,
                "target_price": row.target_price,
                "quantity": row.quantity,
                "opened_at": row.opened_at.isoformat(),
                "closed_at": row.closed_at.isoformat() if row.closed_at else None,
                "exit_price": row.exit_price,
                "exit_reason": row.exit_reason,
                "gross_pnl": row.gross_pnl,
            }
            for row in rows
        ]

    def paper_performance(self, account_id: str | None = None) -> dict[str, Any]:
        with self.sessions() as session:
            statement = select(PaperTradeRecord)
            if account_id is not None:
                statement = statement.where(PaperTradeRecord.account_id == account_id)
            rows = session.scalars(statement).all()
        closed = [row for row in rows if row.status == "CLOSED" and row.gross_pnl is not None]
        wins = sum(1 for row in closed if row.gross_pnl is not None and row.gross_pnl > 0)
        losses = sum(1 for row in closed if row.gross_pnl is not None and row.gross_pnl < 0)
        return {
            "total_trades": len(rows),
            "open_trades": sum(1 for row in rows if row.status == "OPEN"),
            "suspended_trades": sum(1 for row in rows if row.status == "SUSPENDED"),
            "closed_trades": len(closed),
            "winning_trades": wins,
            "losing_trades": losses,
            "win_rate": wins / len(closed) if closed else None,
            "gross_pnl": sum(row.gross_pnl or 0.0 for row in closed),
            "fees_included": False,
            "funding_included": False,
        }

    def historical_replay_data(
        self,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        *,
        candle_limit: int = 100_000,
        order_book_limit: int = 500_000,
    ) -> tuple[tuple[Candle, ...], tuple[HistoricalOrderBookSnapshot, ...]]:
        """Load one venue's candles and locally timestamped book observations.

        The end bound is exclusive. Limits fail closed rather than silently returning
        a truncated dataset that could be mistaken for a complete replay interval.
        """
        if start_at.utcoffset() is None or end_at.utcoffset() is None or start_at >= end_at:
            raise ValueError("Historical replay bounds must be aware and increasing")
        start_utc = start_at.astimezone(UTC)
        end_utc = end_at.astimezone(UTC)
        if not 1 <= candle_limit <= 500_000 or not 1 <= order_book_limit <= 2_000_000:
            raise ValueError("Historical replay limits are outside permitted bounds")

        with self.sessions() as session:
            candle_rows = session.scalars(
                select(CandleRecord)
                .where(
                    CandleRecord.instrument == INSTRUMENT,
                    CandleRecord.source == source,
                    CandleRecord.interval == "1m",
                    CandleRecord.candle_time >= start_utc,
                    CandleRecord.candle_time < end_utc,
                )
                .order_by(CandleRecord.candle_time)
                .limit(candle_limit + 1)
            ).all()
            quote_rows = session.scalars(
                select(MarketQuoteRecord)
                .where(
                    MarketQuoteRecord.instrument == INSTRUMENT,
                    MarketQuoteRecord.source == source,
                    MarketQuoteRecord.book_received_at.is_not(None),
                    MarketQuoteRecord.book_received_at >= start_utc,
                    MarketQuoteRecord.book_received_at < end_utc,
                )
                .order_by(MarketQuoteRecord.book_received_at)
                .limit(order_book_limit + 1)
            ).all()
        if len(candle_rows) > candle_limit:
            raise ValueError("Historical candle limit exceeded; narrow the replay interval")
        if len(quote_rows) > order_book_limit:
            raise ValueError("Historical order-book limit exceeded; narrow the replay interval")

        def as_utc(value: datetime) -> datetime:
            return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)

        candles = tuple(
            Candle(
                as_utc(row.candle_time),
                row.open,
                row.high,
                row.low,
                row.close,
                row.volume,
            )
            for row in candle_rows
        )
        order_books_list: list[HistoricalOrderBookSnapshot] = []
        for row in quote_rows:
            if row.book_received_at is None:
                raise ValueError("Historical quote is missing its book-receipt timestamp")
            order_books_list.append(
                HistoricalOrderBookSnapshot(
                    source=source,
                    timestamp=as_utc(row.book_received_at),
                    best_bid=row.best_bid,
                    best_ask=row.best_ask,
                    bid_depth=row.bid_depth,
                    ask_depth=row.ask_depth,
                )
            )
        order_books = tuple(order_books_list)
        return candles, order_books

    def historical_execution_quotes(
        self,
        source: Source,
        start_at: datetime,
        end_at: datetime,
        *,
        limit: int = 2_000_000,
    ) -> tuple[HistoricalQuote, ...]:
        """Load one venue's timestamped executable top-of-book history.

        Only records with an explicit book receipt timestamp are eligible. Legacy
        rows without that timestamp are excluded rather than assigned a fabricated
        observation time. Depth fields retain their aggregate-depth meaning and are
        not treated as guaranteed fillable size.
        """
        if start_at.utcoffset() is None or end_at.utcoffset() is None or start_at >= end_at:
            raise ValueError("Historical quote bounds must be aware and increasing")
        if not 1 <= limit <= 2_000_000:
            raise ValueError("Historical quote limit is outside permitted bounds")
        start_utc, end_utc = start_at.astimezone(UTC), end_at.astimezone(UTC)
        with self.sessions() as session:
            rows = session.scalars(
                select(MarketQuoteRecord)
                .where(
                    MarketQuoteRecord.instrument == INSTRUMENT,
                    MarketQuoteRecord.source == source,
                    MarketQuoteRecord.book_received_at.is_not(None),
                    MarketQuoteRecord.book_received_at >= start_utc,
                    MarketQuoteRecord.book_received_at < end_utc,
                )
                .order_by(MarketQuoteRecord.book_received_at)
                .limit(limit + 1)
            ).all()
        if len(rows) > limit:
            raise ValueError("Historical quote limit exceeded; narrow the interval")

        def as_utc(value: datetime) -> datetime:
            return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)

        quote_rows: list[HistoricalQuote] = []
        for row in rows:
            if row.book_received_at is None:
                raise ValueError("Historical quote is missing its book-receipt timestamp")
            quote_rows.append(
                HistoricalQuote(
                    source=cast(Source, row.source),
                    observed_at=as_utc(row.book_received_at),
                    best_bid=row.best_bid,
                    best_ask=row.best_ask,
                    bid_depth=row.bid_depth,
                    ask_depth=row.ask_depth,
                )
            )
        quotes = tuple(quote_rows)
        previous: datetime | None = None
        for quote in quotes:
            quote.validate()
            if quote.source != source:
                raise ValueError("Historical quote venue does not match requested source")
            if previous is not None and quote.observed_at <= previous:
                raise ValueError("Historical quote timestamps must be strictly increasing")
            previous = quote.observed_at
        return quotes

    def recent_candles(
        self, instrument: str, source: str, limit: int = 500
    ) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500:
            raise ValueError("Candle limit must be between 1 and 500")
        with self.sessions() as session:
            rows = session.scalars(
                select(CandleRecord)
                .where(CandleRecord.instrument == instrument, CandleRecord.source == source)
                .order_by(desc(CandleRecord.candle_time))
                .limit(limit)
            ).all()
        return [
            {
                "timestamp": row.candle_time.isoformat(),
                "open": row.open,
                "high": row.high,
                "low": row.low,
                "close": row.close,
                "volume": row.volume,
            }
            for row in reversed(rows)
        ]

    def recent_signals(self, instrument: str, limit: int = 50) -> list[dict[str, Any]]:
        if not 1 <= limit <= 200:
            raise ValueError("Signal limit must be between 1 and 200")
        with self.sessions() as session:
            rows = session.scalars(
                select(SignalRecord)
                .where(SignalRecord.instrument == instrument)
                .order_by(desc(SignalRecord.generated_at))
                .limit(limit)
            ).all()
        return [
            {
                "id": row.id,
                "source": row.source,
                "direction": row.direction,
                "generated_at": row.generated_at.isoformat(),
                "observed_price": row.observed_price,
                "entry": row.entry,
                "stop": row.stop,
                "target_1": row.target_1,
                "target_2": row.target_2,
                "rationale": row.rationale,
                "quality_score": row.quality_score,
                "expires_at": row.expires_at.isoformat(),
                "actionability": row.actionability,
                "status": row.status,
                "market_regime": row.market_regime,
                "support": row.support,
                "resistance": row.resistance,
                "range_position": row.range_position,
                "volatility_pct": row.volatility_pct,
                "based_on_candle_at": row.based_on_candle_at.isoformat(),
                "risk_approved": row.risk_approved,
                "risk_reason": row.risk_reason,
                "position_size": row.position_size,
            }
            for row in rows
        ]
