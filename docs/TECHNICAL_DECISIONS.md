# Technical Decisions Register

This register records settled owner decisions and consolidated technical resolutions. Do not reopen settled matters absent a material new fact or failed staging test.

| ID | Decision | Status / notes |
|---|---|---|
| TD-001 | Complete nine-section Nexus Terminal shell from the beginning; only BTC workflow operational initially | Binding |
| TD-002 | Nine main sections; Notifications page via persistent header bell, not tenth section | Owner-selected |
| TD-003 | VPS/cloud-first; browser/device is not the always-on runtime | Binding |
| TD-004 | PostgreSQL from Day 1; Alembic migrations | Consolidated architecture |
| TD-005 | Distinguish connected wallet's observed actual balance from manually configured trading capital; risk sizing uses explicitly selected configured capital, manually editable at any time; future auto-fetch cannot silently replace it | Owner-selected |
| TD-006 | Critical-record RPO target ≤15 minutes | Owner-selected target; conditional, not unconditional |
| TD-007 | WAL heartbeat: fixed UPSERT every 5m; archive_timeout 300s; checker every 2m; freshness threshold 8m pending staging validation; test internal detection and external alert latency in staging | Settled technical reconciliation |
| TD-008 | Better Stack free plan; accept initial/recovery emails if free tier cannot repeat external alerts; no paid upgrade/second monitor | Owner-selected |
| TD-009 | Internal CRITICAL alerts repeat every 15m while operational | Owner-selected |
| TD-010 | One transactional email relay allowed; free tier preferred; no paid plan without approval | Owner-selected constraint |
| TD-011 | Manual backup reminder is completion-based, interval user-configurable; downtime consolidated to one overdue WARNING | Owner-selected |
| TD-012 | Soft-deleted records recoverable for 30 days; Recently Deleted permits restore and confirmed early permanent deletion | Owner-selected |
| TD-013 | Retention unconfigured = Not Yet Set; no automatic deletion until configured; FOREVER allowed | Owner-selected |
| TD-014 | Scheduled retention deletion has no percentage-based pause; provide advance warning and counts/date ranges | Owner-selected |
| TD-015 | Audit excluded from automatic deletion; protected override + second confirmation + tombstone | Owner-selected |
| TD-016 | Backup retention independent from live-data deletion and fully configurable, while preserving the minimum usable recovery chain: the most recent verified base backup covering the protected PITR window plus every subsequent WAL segment needed to restore to each protected recovery point through the latest successfully archived position | Owner-selected retention rule; technical chain definition added for implementation |
| TD-017 | Export-before-delete requires reread and row/schema/checksum/manifest verification; failure aborts batch | Consolidated safeguard |
| TD-018 | Chrony sole clock discipliner; multiple independent time sources and consistent leap policy | Settled technical direction; exact sources verified at setup |
| TD-019 | Same cloud provider for VPS and off-VPS object backup; no second cloud provider | Owner constraint |
| TD-020 | Client-side backup encryption; keys held outside VPS/provider; key recovery tested | Consolidated safeguard |
| TD-021 | Backup isolation: separate project/account boundary where available without extra subscription; object-lock verified; strongest fallback documented if unavailable | Claude condition incorporated |
| TD-022 | No live order execution in Phase 1 | Binding scope boundary |
| TD-023 | Unanimous ChatGPT/Claude/Gemini review for material design agreement plus separate owner Master Approval | Governance |
| TD-024 | No unnecessary repeated owner debates; ChatGPT reconciles routine technical differences using docs/tests | Owner instruction |
| TD-025 | Existing Master Approval authorises controlled execution of the Phase 1.1 task sequence only, subject to dependencies, verification gates, safeguards and owner milestone confirmation; purchases, paid services, additional providers and production deployment requiring approval return to the owner | Owner-approved governance clarification |
| TD-026 | Python 3.13 is the project runtime baseline; `requires-python >=3.13` and `.python-version` pin the supported minor line | P11-02 baseline; package wheel compatibility verified by hosted CI |
| TD-027 | `uv` is the dependency/lock tool; commit `uv.lock`, pin the CI `uv` release, and require `uv lock --check` plus `uv sync --locked` | P11-02 baseline; verified by hosted CI |
| TD-028 | GitHub-hosted `ubuntu-24.04` runners provide P11-02 cloud build/CI; ephemeral runners do not replace VPS/staging verification | P11-02 baseline; verified by hosted CI |
| TD-029 | GitHub Actions use full-SHA-pinned third-party actions, minimum `contents: read` permissions and no `pull_request_target` for untrusted test workflows | P11-02 security baseline; verified by workflow inspection |
| TD-030 | Recovery Time Objective (RTO): maximum 1 hour | Owner-approved target, accepted 2026-12-04; measure through restore drills; not an unconditional guarantee during provider-wide failure |
| TD-031 | Nexus is infrastructure-independent and portable: provider-neutral application core; provider/host-specific provisioning isolated under deployment definitions; repeatable/idempotent deployment on compatible Linux; standard PostgreSQL/Alembic and portable backup/WAL recovery; stable authenticated versioned API; production data and runtime secrets remain outside GitHub; migration/recovery rehearsed and measured against approved RPO/RTO | Owner-approved 2026-12-05 after design-level technical review. Does not authorize a second provider, additional service, purchase, production deployment, GitHub production deployment credentials, production environment secrets, production deployment workflows, multi-cloud, or later-phase client implementation; each GitHub production deployment item requires separate explicit owner approval. |
| TD-032 | Hyperliquid BTC-USDC authoritative BTC market-data/signal source; Binance BTCUSDC fallback-only, with matching spot/perpetual market type to be confirmed for Hyperliquid data failure; no BTCUSDT substitution or silent venue blending | Owner MOBE order, 2026-12-10; adapter implementation and instrument verification pending |
| TD-033 | MOBE authorizes end-to-end initial BTC intelligence implementation and staging verification without routine milestone pauses or unanimous three-AI review within the exact BTC scope | Owner MOBE order, 2026-12-10; see DEC-022/APR-011. No live order execution, production trading, unrelated assets/scope, new providers/paid services; all data integrity, risk veto, portability and production-data safeguards remain binding |

### DMC scope requirements (owner-approved)
- Export formats: CSV, JSON and Parquet; export manifest records schema/version.
- Deletion granularity: individual records, selected records, date ranges and entire categories.
- Managed categories: market history/candles; signals; news/catalysts; paper-trading history; backtesting; research/analysis; system/diagnostic logs; and audit records as a distinct protected category.
- Audit records are not system/diagnostic logs and remain excluded from automatic deletion.

### Pending verification, not owner decisions
- Before P11-09, owner confirmation is required for the encryption-key custodian and the exact location/form of an offline recovery copy; key-recovery testing remains mandatory.
- Before P11-14, verify and record whether GitHub secret scanning and push protection are available and enabled for the public repository; do not assume their state.
- The purchased VPS is Contabo (6 vCPU, 12 GB RAM, 100 GB NVMe, Ubuntu 24.04, 300 Mbit/s, two snapshots; EU region). Exact datacenter, latency suitability, current server state and same-provider object-storage availability/cost remain to be verified. The earlier OVHcloud order was cancelled; see HIST-20261208-002.
- Object-lock availability and backup storage pricing.
- Better Stack free-tier exact feature limits.
- Email relay selection.
- Chrony/NTP source list and leap policy.
- Exact BTC source hierarchy is now fixed by TD-032; native symbol/contract conventions and adapter behavior remain to be verified during implementation.
- Python 3.14 adoption is deferred; do not change the Python 3.13 baseline without a reviewed compatibility decision.
