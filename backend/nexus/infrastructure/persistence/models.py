from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, Float, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CandleRecord(Base):
    __tablename__ = "market_candles"
    __table_args__ = (
        UniqueConstraint(
            "instrument", "source", "interval", "candle_time", name="uq_market_candle_identity"
        ),
        Index("ix_market_candles_instrument_source_time", "instrument", "source", "candle_time"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    instrument: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    interval: Mapped[str] = mapped_column(String(8), nullable=False)
    candle_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float] = mapped_column(Float, nullable=False)
    high: Mapped[float] = mapped_column(Float, nullable=False)
    low: Mapped[float] = mapped_column(Float, nullable=False)
    close: Mapped[float] = mapped_column(Float, nullable=False)
    volume: Mapped[float] = mapped_column(Float, nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class SignalRecord(Base):
    __tablename__ = "signals"
    __table_args__ = (Index("ix_signals_instrument_generated", "instrument", "generated_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    instrument: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    based_on_candle_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    observed_price: Mapped[float] = mapped_column(Float, nullable=False)
    entry: Mapped[float | None] = mapped_column(Float)
    stop: Mapped[float | None] = mapped_column(Float)
    target_1: Mapped[float | None] = mapped_column(Float)
    target_2: Mapped[float | None] = mapped_column(Float)
    rationale: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    quality_score: Mapped[int] = mapped_column(Integer, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    invalidation: Mapped[str] = mapped_column(String(500), nullable=False)
    actionability: Mapped[str] = mapped_column(String(40), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    market_regime: Mapped[str] = mapped_column(String(24), nullable=False)
    support: Mapped[float] = mapped_column(Float, nullable=False)
    resistance: Mapped[float] = mapped_column(Float, nullable=False)
    range_position: Mapped[float] = mapped_column(Float, nullable=False)
    volatility_pct: Mapped[float] = mapped_column(Float, nullable=False)
    risk_approved: Mapped[bool] = mapped_column(nullable=False)
    risk_reason: Mapped[str] = mapped_column(String(500), nullable=False)
    position_size: Mapped[float | None] = mapped_column(Float)


class MarketQuoteRecord(Base):
    __tablename__ = "market_quotes"
    __table_args__ = (
        Index("ix_market_quotes_instrument_source_time", "instrument", "source", "received_at"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    instrument: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    book_received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    mid_price: Mapped[float] = mapped_column(Float, nullable=False)
    best_bid: Mapped[float] = mapped_column(Float, nullable=False)
    best_ask: Mapped[float] = mapped_column(Float, nullable=False)
    bid_depth: Mapped[float] = mapped_column(Float, nullable=False)
    ask_depth: Mapped[float] = mapped_column(Float, nullable=False)


class FundingEventRecord(Base):
    __tablename__ = "funding_events"
    __table_args__ = (
        UniqueConstraint(
            "instrument", "source", "funding_time", name="uq_funding_event_identity"
        ),
        Index("ix_funding_events_instrument_source_time", "instrument", "source", "funding_time"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    instrument: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    funding_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    funding_rate: Mapped[float] = mapped_column(Float, nullable=False)
    reference_price: Mapped[float | None] = mapped_column(Float)
    price_basis: Mapped[str | None] = mapped_column(String(16))
    rate_type: Mapped[str | None] = mapped_column(String(24))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    raw_payload: Mapped[dict[str, Any] | None] = mapped_column(JSON)


class RiskConfigRecord(Base):
    __tablename__ = "risk_configs"

    account_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    configured_capital: Mapped[float] = mapped_column(Float, nullable=False)
    risk_fraction: Mapped[float] = mapped_column(Float, nullable=False)
    max_notional_fraction: Mapped[float] = mapped_column(Float, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class SystemSettingRecord(Base):
    __tablename__ = "system_settings"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(String(500), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class PaperTradeRecord(Base):
    __tablename__ = "paper_trades"
    __table_args__ = (
        Index("ix_paper_trades_status_opened", "status", "opened_at"),
        Index("ix_paper_trades_instrument_opened", "instrument", "opened_at"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    instrument: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(24), nullable=False)
    signal_id: Mapped[str] = mapped_column(String(64), nullable=False)
    account_id: Mapped[str] = mapped_column(String(64), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    status: Mapped[str] = mapped_column(String(12), nullable=False)
    entry_price: Mapped[float] = mapped_column(Float, nullable=False)
    stop_price: Mapped[float] = mapped_column(Float, nullable=False)
    target_price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    based_on_candle_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    exit_price: Mapped[float | None] = mapped_column(Float)
    exit_reason: Mapped[str | None] = mapped_column(String(24))
    gross_pnl: Mapped[float | None] = mapped_column(Float)
