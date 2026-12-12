# API Specification — Initial Foundation

This document defines API boundaries for Phase 1.1. It does not claim endpoints are implemented. Exact paths and schemas are finalized alongside implementation and recorded here before client integration.

## API conventions
- Prefix: `/api/v1`.
- JSON request/response bodies, Pydantic validation.
- UTC timestamps in ISO 8601.
- Explicit error envelope with stable machine-readable code, safe message and request/correlation ID.
- Authentication and authorization required for private operational endpoints.
- Health endpoints expose status without leaking secrets or internal credentials.
- Never return provider credentials, private keys, environment values or sensitive stack traces.

## Foundation endpoint groups (planned)
| Group | Purpose | Phase 1.1 status |
|---|---|---|
| `/health/live` | Process liveness | Planned |
| `/health/ready` | Dependency readiness | Planned |
| `/system/status` | Safe system health/time/data status | Planned |
| `/instruments` | Instrument catalogue and metadata | Planned |
| `/settings` | Authorized operational settings | Planned |
| `/notifications` | Notification list/state/ack/read actions | Contract to be refined |
| `/data-management` | DMC policy/status, export manifests and deletion workflow foundations | Planned / future contract to be refined; not implemented |
| `/backup-reminders` | User-configurable completion-based backup-export reminder settings/status | Planned / future contract to be refined; not implemented |
| `/risk/account` | Selected account's configured trading capital, distinct from connected wallet actual balance; manual override | Contract to be refined |
| `/docs` | API schema in non-production or protected access | Deployment policy required |

## Domain contracts
- Instrument identifiers are structured and provider/exchange aware; symbols alone are not globally unique.
- Risk sizing uses explicitly selected configured trading capital, which is distinct from a connected wallet's observed actual balance. A wallet balance update must not silently change configured trading capital. Manual entry/override remains available; changes identify the selected account and record audit metadata.
- Notification read/acknowledgement never resolves an incident; only verified recovery does.
- WIP UI pages must not call unavailable future endpoints or show fabricated data. Phase 1.1 pages must not call `/data-management` or `/backup-reminders`; they may show only clearly labelled WIP states.
- No endpoint for placing real exchange orders is in Phase 1.

## Implementation gate
Before API integration, publish exact schemas, status/error semantics, auth policy and tests. This document is a design contract, not evidence of implementation.

## Implemented BTC paper-trading endpoint — 2026-12-10

| Method/path | Authentication | Purpose | Status |
|---|---|---|---|
| GET /api/v1/paper-trading?limit=100 | Required session/Bearer token | Returns the active account's paper-trade summary, recent trade rows, execution mode and explicit simulation assumptions. limit is 1–500. | Implemented; backend CI verified; staging deployment pending |

Response includes account_id, summary (total_trades, open_trades, suspended_trades, closed_trades, wins/losses, win rate, gross PnL, fees/funding inclusion flags), trades, execution_mode SIMULATED_ONLY, and assumptions.

Paper-trading lifecycle is backend-driven and not an order API. Only risk-approved ACTIVE directional signals create simulated positions. Trades are scoped to the selected account and source venue. A source change or total feed loss suspends a position; it is evaluated only against its original venue's completed 1m candles. If stop and TP1 are both crossed in one candle, stop is assumed first. Gross PnL excludes fees, funding and slippage. No endpoint places, cancels or modifies real exchange orders.


### Historical backtest response metrics — 2026-12-11

The authenticated `POST /api/v1/backtesting/run` response exposes the replay funnel under `data_quality`:
- `decisions`: actual invocations of the production signal path after the open-position guard.
- `decisions_with_book` and `missing_book`: decisions with and without a sufficiently fresh same-venue historical order-book observation.
- `suppressed_while_open`: candle opportunities skipped because a simulated position had not yet exited.
- `no_trade`, `risk_rejected`, and `risk_approved`: production signal and risk funnel counts.
- `entry_skipped`: risk-approved setups for which next-open entry was invalidated or missed.
- `censored`: setups whose expiry path is not fully present at the end of the requested historical dataset.

These are distinct categories; they should not be collapsed into one denominator. This endpoint is historical replay only and does not submit orders.


### Historical replay data coverage — 2026-12-11

| Method/path | Authentication | Purpose | Status |
|---|---|---|---|
| GET /api/v1/backtesting/coverage?source=hyperliquid&start_at=...&end_at=...&max_book_age_seconds=10 | Required session/Bearer token | Reports persisted 1m candle coverage/continuity, invalid candle/book counts, historical book observation count, and fresh same-venue book availability at candidate decision boundaries. | Implemented; CI pending |

The response includes requested bounds, expected/available candle counts, coverage percentage, first/last candle timestamps, missing-minute interval count, interval completeness, minimum-history status, order-book observation/validity counts, cross-venue order-book mismatch count (mismatched_order_book_source_count), candidate decision-boundary count, boundaries with/without fresh books, freshness coverage percentage and replay_ready. The mismatched_order_book_source_count metric counts observations returned for a venue other than the selected source; any mismatch blocks readiness. Candidate boundaries are not actual strategy evaluations: production replay may suppress evaluations while a paper position is open. Replay readiness requires a complete interval, sufficient warm-up history, valid historical book data and at least one decision with a fresh book. The endpoint reports readiness only for the selected venue; mismatched-venue order-book observations are excluded and block readiness. It does not mix Hyperliquid and Binance datasets. It does not imply that a replay has positive expectancy or that the strategy is validated.


### Compounded portfolio accounting — 2026-12-13

The historical replay response now adds `portfolio_summary` and `portfolio_trades` alongside the existing basis-point-only sequential trade summary.

- Position quantity is recomputed at each entry from current simulated equity and the actual next-candle fill price:
  `min((current_equity × risk_fraction) / abs(fill_price − stop_price), (current_equity × max_notional_fraction) / fill_price)`.
- Each portfolio trade reports quantity, notional, stop-risk amount, equity before/after and realized net PnL. Net PnL is calculated as actual entry notional multiplied by the trade's net return in basis points.
- Equity compounds sequentially after each closed trade. The summary reports initial/final equity, net return percentage, trade count, winning/losing trades, peak-to-trough percentage drawdown and a bankruptcy flag.
- The current replay permits one position at a time. It stops opening new positions if equity is depleted.

This is a meaningful improvement over additive basis-point drawdown, but it is not a complete derivatives account simulator. It does not yet model exchange margin tiers, leverage, maintenance margin, liquidation, funding timestamps, partial fills, queue position, market impact or concurrent positions. Results remain historical research, not a profitability claim or live-trading authorization.


Dynamic-equity risk approval — 2026-12-13: Production replay now evaluates each subsequent signal against the portfolio's current simulated equity after the preceding completed trade, not the original static balance. The replay applies each trade's actual-fill-based portfolio PnL immediately to its running equity before evaluating the next signal. The final portfolio report is independently recomputed over the complete sequential trade list. This keeps the risk veto, position sizing and compounded equity path aligned. A regression test captures the capital passed into each risk evaluation after consecutive losses.


**Drawdown interpretation:** The portfolio replay's maximum drawdown is calculated from the closed-trade realized equity curve. It does not include unrealized intratrade adverse excursion, liquidation risk or intrabar margin depletion. Treat it as realized closed-trade drawdown, not maximum account drawdown.
