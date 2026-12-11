# Data Dictionary — Initial Foundation

The schema is implemented through PostgreSQL migrations. This is a conceptual dictionary; exact columns, constraints, indexes and migrations must be reviewed before production use.

| Entity | Purpose | Key integrity requirements |
|---|---|---|
| Instrument | Tradable/trackable instrument metadata | Stable structured identity; asset class, venue/provider, symbol, quote/base where relevant; availability status |
| MarketDataRecord | Received/normalized market observation | Source and receipt timestamps, processing timestamp, provider, validation/freshness state |
| Signal | Proposed trading opportunity and lifecycle | Direction, generation time, observed price, entry/stop/targets, rationale, freshness, expiry, invalidation |
| RiskDecision | Independent risk-engine assessment | Account reference, balance snapshot, inputs, result, veto/reason, calculation version |
| TradingAccount | Explicit trading account/wallet selection and risk-capital configuration | Distinguish connected wallet's observed actual balance from configured trading capital; risk sizing uses explicitly selected configured capital; manual override and audit trail; never assume main wallet |
| PaperTrade | Simulated execution record | Distinct from live activity; linked signal/strategy; costs and timestamps |
| NotificationIncident | Fault lifecycle | ACTIVE/RESOLVED independent of read/ack state; recurrence creates new incident |
| RetentionPolicy | Per-category retention configuration | Unconfigured = Not Yet Set; FOREVER supported; no implicit deletion |
| ExportManifest | Verified pre-delete export evidence | Scope, export format (CSV/JSON/Parquet), schema/version, row count, checksum, verification result and timestamp |
| AuditRecord | Protected audit trail | Distinct from system/diagnostic logs; no automatic deletion; manual protected override and second confirmation |
| AuditTombstone | Durable record of a manually authorised audit-record deletion | Records deletion event, target/reference, actor, time and confirmation context; itself protected from the deletion it records |
| DeletedRecord | Soft-delete/recovery metadata | 30-day grace; restore or confirmed early permanent purge |
| BackupRecord | Backup inventory and recovery-chain metadata | Base/WAL chain identity, location, integrity, encryption/key reference and verification |
| BackupRetentionPolicy | Independent backup lifecycle | Configurable; must protect minimum usable recovery chain |
| BackupReminderConfig | Completion-based manual backup-export reminder settings | User-configurable interval; due from last completion or enable time; interval changes recalculate immediately |
| NotificationDeliveryAttempt | Delivery attempt and outcome for an incident notification | Records channel, attempt time and delivery outcome; does not resolve the underlying incident |

## Time and provenance
Store timestamps in UTC. Preserve source timestamps separately from local receipt/processing times. Display timezone is configurable. Retain provider/source provenance and validation outcomes.

## Managed data categories and export/deletion scope
The DMC must support CSV, JSON and Parquet exports. Manual deletion scope must support individual records, selected records, date ranges and entire categories. Managed categories are:
- Market history/candles.
- Signals, including suspended, expired and invalidated signals.
- News/catalysts.
- Paper-trading history.
- Backtesting.
- Research/analysis.
- System/diagnostic logs.
- Audit records, maintained as a distinct protected category and never grouped with system/diagnostic logs.

Detailed tables, columns, constraints and indexes are deferred to the migration design. That deferral cannot weaken the invariants below.

## Retention and deletion invariants
- No automatic deletion until a per-category policy is configured.
- Soft-delete is recoverable for 30 days; Recently Deleted supports restore and explicitly confirmed early permanent deletion.
- Export-before-delete must reread and verify export contents, schema, row count and checksum/manifest; any failure aborts deletion batch.
- Audit records are excluded from automatic retention deletion and remain separate from system/diagnostic logs.
- Manual audit-record removal requires a protected override and second confirmation; an independently protected tombstone must preserve the deletion event.
- Live-record deletion does not alter independent, fully configurable backup retention.
- Backup-retention enforcement must protect the minimum usable base-backup plus continuous WAL recovery chain; no retention policy may delete a required link.

## Implemented paper-trading record — migration 0002

paper_trades stores simulated positions separately from live exchange activity:

| Column | Meaning |
|---|---|
| id | Deterministic account-scoped paper-trade identifier |
| instrument, source | Structured BTC perpetual instrument and venue used for the simulation |
| signal_id, account_id | Source signal identity and selected account scope |
| direction, status | LONG/SHORT and OPEN/SUSPENDED/CLOSED lifecycle |
| entry_price, stop_price, target_price, quantity | Simulated entry, stop, TP1 and risk-approved size |
| based_on_candle_at, opened_at | Signal candle and simulation creation timestamps |
| closed_at, exit_price, exit_reason, gross_pnl | Simulated exit and gross result; nullable until closed |

Indexes support status/open-time and instrument/open-time lookups. Source mismatch and total feed loss suspend an open simulation. It can resume only when its original source is validated again. Fees, funding and slippage are not included in gross PnL. This table contains no exchange order IDs and is not evidence of real fills.
