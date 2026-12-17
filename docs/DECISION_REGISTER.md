# Nexus Decision Register

This is the human-readable index of decisions. The detailed technical record remains in [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md); the operative product specification remains [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md). This index captures owner choices, rationale and scope so decisions can be found without searching chat history.

| ID | Decision | Authority/status | Notes |
|---|---|---|---|
| DEC-001 | Complete nine-section Nexus Terminal shell from the beginning; BTC workflow initially operational; other features WIP | Owner requirement / Binding | No fake data or unsupported operational claims |
| DEC-002 | Market intelligence combines chart/market-structure analysis with news, macro, catalysts, sentiment and cross-market context | Owner requirement / Binding direction | Nexus must judge market conditions, not just display indicators |
| DEC-003 | No live order execution in Phase 1 | Owner requirement / Binding | Decision support and paper trading only |
| DEC-004 | Trading risk uses manually configurable selected-account trading capital, not an assumed main wallet | Owner decision / Binding | Future balance integrations cannot silently override manual configuration |
| DEC-005 | Nine main navigation sections; notifications via persistent bell and dedicated page | Owner decision | No tenth main section |
| DEC-006 | Critical-record RPO target ≤15 minutes | Owner decision / Conditional target | Does not guarantee recovery during provider/archive failure |
| DEC-007 | Recovery Time Objective ≤1 hour | Owner decision / Target | Must be measured by restore drills; not unconditional |
| DEC-008 | VPS and off-VPS object backups remain with same cloud provider | Owner constraint | No second cloud provider |
| DEC-009 | Periodic export/download of important data to owner's own computer | Owner decision | Secondary recovery copy; does not replace primary WAL/PITR chain |
| DEC-010 | Better Stack free plan; accept initial/recovery external alerts if repeat unavailable | Owner decision | No paid upgrade or second monitoring provider solely for repeats |
| DEC-011 | Internal critical notifications repeat every 15 minutes while operational | Owner decision | Email failure must not disable internal alerts |
| DEC-012 | One external transactional email relay permitted in principle | Owner decision in principle | Provider/design subject to existing technical review and approval gates; free tier preferred |
| DEC-013 | Soft-deleted records recoverable for 30 days; early permanent deletion available with safeguards | Owner decision | Recently Deleted supports restore and explicit permanent deletion |
| DEC-014 | Retention automatically applies once configured; no percentage-based pause | Owner decision | Advance warnings and accurate counts/date ranges required |
| DEC-015 | Backup retention independent of live-data retention and preserves minimum usable recovery chain | Owner decision | See TD-016 for chain definition |
| DEC-016 | Infrastructure-independent application core; provider-specific operations isolated under deployment definitions | Owner-approved portability direction | No second provider, extra service, production workflow or deployment authorization implied |
| DEC-017 | Public GitHub repository is intentional to enable Claude access | Owner instruction | Keep secrets/private infrastructure details out; do not treat public visibility as accidental |
| DEC-018 | Every Nexus discussion/outcome must be recorded in readable GitHub documentation | Owner master instruction, 2026-12-07 | This documentation system implements the requirement |
| DEC-019 | Unanimous three-AI review bypassed for this documentation-system change only | Explicit owner master order, 2026-12-07 | Narrow waiver; all unrelated gates remain unless explicitly changed |
| DEC-020 | Contabo VPS is the actual purchased server; the cancelled OVH order is not the active host | Owner-confirmed infrastructure fact, 2026-12-07/08 | Known spec: 6 vCPU, 12 GB RAM, 100 GB NVMe, Ubuntu 24.04, 300 Mbit/s, two snapshots; EU region, exact datacenter pending. Purchase does not mean server configured or connected. No new purchase or production authorization implied. See HIST-20261208-002. |
| DEC-021 | Hyperliquid BTC-USDC perpetual futures is authoritative for Nexus BTC market data and signals; Binance USDⓈ-M BTCUSDC perpetual is fallback-only | Owner MOBE order + explicit market-type confirmation, 2026-12-10 | Hyperliquid perp coin `BTC`; Binance USDⓈ-M futures symbol `BTCUSDC`. No spot or BTCUSDT substitution, no cross-venue blending, explicit source/failover labels; validate Hyperliquid recovery before failback. MOBE waives unanimous three-AI review for this order's scope only. |
| DEC-022 | MOBE authorizes end-to-end implementation and staging verification of the initial BTC intelligence system without routine milestone pauses or unanimous three-AI review within the exact BTC scope | Explicit owner MOBE order, 2026-12-10 | Includes backend, data, persistence, analysis/signals, risk veto, API, frontend, health/tests and staging. Excludes live orders, production trading, unrelated assets/scope, new providers/paid services; retains data/risk safeguards and portability. See APR-011 and HIST-20261210-004. |

| DEC-023 | Integrated, event-aware market intelligence: combine chart/technical and market-structure evidence with verified global news/catalysts, macro, sentiment, derivatives and cross-market context; explain evidence and uncertainty before LONG/SHORT/NO TRADE | Owner requirement clarification, 2026-12-13 / Binding product direction within existing BTC scope | Promptly detect and corroborate material events; retain source/time provenance; distinguish confirmed facts from speculation; compare event thesis with market reaction; include invalidation and risk. No headline-only trading, guaranteed detection/profitability, new provider/paid service, asset expansion or live trading implied. See HIST-20261213-006 and OWNER_REQUIREMENTS.md. |

## Existing detailed technical decisions

See [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) for TD-001 onward, including WAL/archive timing, DMC safeguards, clock discipline, encryption, retention-chain requirements, Python/CI baseline and portability constraints.

## Change protocol

- Never delete a decision because it is superseded.
- Add a new DEC ID, mark the old decision superseded, and cross-link both.
- Record whether a decision is owner-selected, technically consolidated, proposed, approved, implemented or verified.
- If a decision has a limited scope, state the boundary explicitly.
- If the owner changes a standing governance rule, record the exact scope of the change; do not generalize it.
