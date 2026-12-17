# UBMPC Nexus — Master Development Blueprint V1.1

**Project:** UBMPC Nexus  
**Main interface:** Nexus Terminal  
**Owner:** UBMPC  
**Status:** Phase 1.1 authorised for controlled execution, subject to task sequence and gates  
**Baseline:** Original V1.0 preserved at [MASTER_BLUEPRINT_V1.0.md](MASTER_BLUEPRINT_V1.0.md)

## 1. Authority and change control

This V1.1 document consolidates the available V1.0 baseline, unanimous ChatGPT/Claude/Gemini design reviews, and owner decisions recorded before Phase 1.1 Master Approval. The preserved `docs/MASTER_BLUEPRINT_V1.0.md` archival copy is incomplete: it ends mid-sentence in Section 16 at the words **“The mi”**. No missing text has been reconstructed, and no complete original V1.0 source has been verified or used. V1.1 is the operative consolidated specification; the incomplete V1.0 copy is retained for historical traceability. If a conflict is found, record the discrepancy and apply the latest explicit owner decision and approved consolidated specification.

The owner is the final authority. The owner has granted Master Approval for **controlled execution of the Phase 1.1 task sequence only**, subject to task dependencies, documented pre-deployment verification gates, security/recovery safeguards, testing, and owner confirmation of completed milestones. This approval is not blanket authority for unrestricted deployment, production release, later phases, or scope expansion. Any purchase, paid subscription, additional provider, or production deployment requiring owner approval must return to the owner for explicit approval before that action. No paid subscription, additional cloud provider, purchase, or functionality outside the approved scope is authorised. Technical implementation must not be expanded into later phases.

ChatGPT is integration lead and consolidates routine technical choices. Claude and Gemini provide independent review when their tools permit. Unanimous review agreement and separate owner Master Approval remain mandatory for material design changes or work outside this approved scope. Routine technical disagreements are resolved through documentation, engineering judgement and staging tests, not repeated owner debates.

## 2. Product objective and scope

Nexus is a private, multi-asset financial intelligence and trading decision-support platform. The complete Nexus Terminal interface is built from the beginning, while only the BTC trading-intelligence workflow becomes operational in the initial release.

### Nine main navigation sections
1. Overview
2. Markets
3. Intelligence
4. Newsroom
5. Signals
6. Risk Centre
7. Research Lab
8. Performance
9. Settings

A persistent header notification bell opens a dedicated Notifications page. Notifications is not a tenth main navigation section.

All sections must be navigable and professionally laid out. Any non-operational capability must display an explicit Work in Progress state. No fake live values, fabricated charts, signals, news, backtest results or paper-trading performance may be shown.

### Operational priority
BTC is the only initially fully operational trading-intelligence instrument. Scope includes validated live market data, freshness/latency controls, technical and market-structure analysis, range detection, regime identification, relevant news/catalysts, reliable derivatives metrics where available, long/short opportunity detection, entry/stop/target and R:R calculations, signal lifecycle and invalidation, independent risk gating, historical research, backtesting foundations and paper trading.

ETH/SOL and a small cross-asset catalogue may be listed or show basic market visibility where reliable data exists, but must not be represented as fully operational. Other assets and future modules remain clearly marked WIP. No live order execution, exchange trading credentials or real-money order placement is authorised in Phase 1.

## 3. Dashboard and placeholders

Every future or not-yet-operational page must clearly state that its interface is prepared but its underlying functionality is not operational. Placeholder pages must not import or subscribe to market-data services. A shared placeholder component and explicit capability status are preferred. Page presence is not evidence of feature completion.

## 4. Approved technical direction

- Backend: Python, FastAPI, Pydantic; Pandas/NumPy where justified.
- Frontend: React, TypeScript and Vite.
- Database: PostgreSQL from Day 1, with Alembic migrations.
- Configuration: validated YAML/environment configuration; secrets never committed.
- Testing: pytest plus appropriate frontend tests.
- Time: UTC storage; configurable display timezone.
- Runtime: VPS/cloud-first; services continue independently of the owner's device/browser.
- Process management: systemd/scheduler initially; avoid adding Celery, Redis or other infrastructure unless a documented need is demonstrated.
- Development, staging and production are separated. Staging may share the VPS only if isolation and resource limits are demonstrably safe; otherwise revisit within approved provider/cost constraints.
- Secure SSH, firewall, HTTPS, least privilege, protected secrets, service health checks, security updates, backups and recovery tests are required.

### Infrastructure independence and portability (owner-approved 2026-12-05)

Nexus is an infrastructure-independent, modular platform. The application core must not depend on a particular VPS provider, hosting account, domain, website, frontend or provider SDK. The chosen provider is a replaceable runtime location, not an architectural owner of Nexus.

- Keep domain/business logic and application services provider-neutral. Core application code must not import provider SDKs or assume provider-specific CLIs for compute, DNS, firewall or storage administration.
- Isolate host/provider-specific provisioning, OS baseline, firewall, systemd, time-sync, monitoring and backup-transfer configuration in replaceable deployment definitions under `deployment/`; do not mix these concerns into `backend/` or domain logic.
- Use standard Linux, PostgreSQL and Alembic. Keep PostgreSQL major-version compatibility explicit; use deliberate, tested upgrade procedures rather than assuming arbitrary cross-major restores.
- Access object storage through a replaceable adapter/configuration boundary. Prefer an S3-compatible interface when the selected same-provider storage supports it; do not require an additional provider or service merely to obtain S3 compatibility.
- Deployment must be repeatable and idempotent from version-controlled non-secret definitions and locked application dependencies. Select the simplest maintainable implementation; no mandatory choice between shell tooling, Ansible or containers is made by this principle.
- Web, mobile, desktop and other authorized clients consume the documented authenticated versioned API; clients must never connect directly to PostgreSQL. Future clients are not thereby authorized for Phase 1.1 implementation.
- Production runtime secrets, database contents, backup artifacts and encryption recovery keys remain outside the public GitHub repository. GitHub is the canonical source for reviewed code and non-secret deployment definitions, not the production data store or sole recovery trust anchor.
- GitHub production deployment credentials, production environment secrets and any production deployment workflow are not authorized by Phase 1.1 documentation or portability approval; each requires separate explicit owner approval.
- Provider migration/recovery must be documented and rehearsed only within an owner-approved staging environment. Restore the verified base-backup/WAL chain, validate services and data, then test the cutover/rollback procedure without touching production. Record measured recovery duration against the approved one-hour RTO and observed data loss against the conditional 15-minute RPO. The rehearsal must not provision an additional host or incur cost unless separately approved. If no suitable staging environment is approved or available, record the rehearsal as gated; do not claim portability acceptance.
- Keep provider-specific features replaceable. Do not introduce Kubernetes, multi-cloud abstraction frameworks, active-active multi-provider deployment, a second database, message broker, cache or additional paid service solely for portability.

This requirement does not authorize a second cloud provider, new paid service, VPS purchase, production deployment, GitHub production deployment credentials, production environment secrets, a production deployment workflow, additional client, multi-cloud operation or Phase 1.1 scope expansion. Each of the GitHub production deployment items requires separate explicit owner approval. Existing same-provider VPS/object-storage constraint and all owner approval gates remain binding.

Material stack changes require documented rationale and governance review. No second cloud provider is allowed. VPS and backup storage should use the same provider; backup isolation must still be enforced.

## 5. Data, signal and risk integrity

Market data is WebSocket-first where supported, with REST snapshots/recovery. Track source, receipt and processing timestamps, age, provider and feed health. Detect gaps, stale/out-of-order updates and reconnect safely. Stale, incomplete or untrusted data suppresses dependent actionable signals.

Signals have explicit generation time, observed/current price, entry zone, stop, targets, rationale, quality/confidence basis, freshness, expiry and invalidation. NO TRADE is a valid outcome. No unsupported precision or guaranteed probability claims.

Risk is an independent veto layer. Position size derives from explicitly selected **configured trading capital**, acceptable risk and stop distance—not maximum leverage or an assumed main wallet. Configured trading capital is distinct from a connected wallet's observed actual balance: a wallet balance change must not silently change the capital selected for risk sizing. The owner can manually enter/change the configured trading capital for the active trading account at any time. Future wallet connections may retrieve and display actual balances but cannot remove manual override or silently replace configured trading capital. Risk configuration must not bypass the risk engine. Illustrative risk percentages in V1.0 are examples, not final owner-set values.

Historical, simulated and live records remain distinct. Phase 1 uses paper trading only; no live execution.

## 6. Time integrity

Chrony is the sole clock discipliner; competing time daemons are disabled. Use multiple independent time sources with consistent leap/smear policy, and monitor offset, dispersion, delay, source health and monotonic-clock sanity. Exact sources and thresholds are verified during setup. Untrusted clock state suppresses actionable signals.

## 7. Backup, recovery and Data Management Centre

Owner-selected critical-record RPO target: maximum 15 minutes, conditional on successful WAL archiving and provider/VPS availability. This is not an unconditional guarantee during outages, archive failure, disk exhaustion or loss of unarchived WAL. Owner-approved RTO target: maximum 1 hour. This is the recovery objective to be measured through restore drills, not an unconditional guarantee during provider-wide failure or other circumstances outside the system's control.

PostgreSQL base backups plus WAL/PITR are stored off-VPS in same-provider object storage, with separate project/account boundary where available without an additional subscription. Backup credentials are isolated and write-restricted/append-only where supported. Verify object-lock; if unavailable, use the strongest feasible versioning/deletion-denied fallback and document the limitation. Encryption is client-side; keys are held outside the VPS/provider and key recovery is included in restore drills. The minimum usable recovery chain is the most recent verified base backup covering the protected PITR window plus every subsequent WAL segment required to restore to each protected recovery point through the latest successfully archived position. No retention or deletion operation may remove a base backup or WAL segment required by that chain.

WAL design is settled: fixed single-row UPSERT heartbeat every 5 minutes; archive_timeout 300 seconds; local WAL checker every 2 minutes; internal archive freshness threshold 8 minutes, validated in staging; Better Stack heartbeat period 5 minutes and grace 15 minutes subject to free-plan verification; monitor pg_stat_archiver, remote WAL object presence, disk headroom, failures, autovacuum/dead tuples and weekly WAL/archive growth. Application-level verification supplements but does not replace the fixed heartbeat. The 15-minute RPO remains conditional.

### Data Management Centre boundaries
Phase 1.1 establishes schemas and foundations for retention policies, backup records, export manifests, protected audit tombstones and recovery-chain safeguards, plus the interface shell. Supported export formats are **CSV, JSON and Parquet**; each export manifest records the applicable schema/version. Manual deletion must support **individual records, selected records, date ranges and entire categories**. Managed categories include market history/candles; signals (including suspended, expired and invalidated); news/catalysts; paper-trading history; backtesting; research/analysis; system/diagnostic logs; and audit records. Audit records are a distinct protected category, not part of system/diagnostic logs, and remain excluded from automatic deletion. Before substantial operational BTC data accumulates in production, full enforcement must pass staging tests:
- Per-category retention for each managed category; unconfigured means Not Yet Set; no automatic deletion until explicitly configured; FOREVER is allowed.
- Soft-delete with 30-day recovery grace period; Recently Deleted supports restore and earlier permanent deletion with explicit confirmation.
- Scheduled retention deletion runs automatically once configured, with advance warnings and accurate counts/date ranges; no percentage-based pause.
- Audit records excluded from automatic deletion. Manual deletion only via protected override and second confirmation, with a protected tombstone recording the deletion event.
- Backup retention has an independent configurable schedule and is not shortened by live-data deletion.
- Protect the minimum usable recovery chain from deletion.
- Export-before-delete: create export, reread and verify row/schema/checksum/manifest; any failure aborts the batch.
- User's Export Completed action is an attestation, not proof that an external file is valid.

No production BTC data accumulation before these DMC safeguards pass staging.

## 8. Monitoring and notifications

Better Stack free plan is the selected external monitor (Option B). If its free tier cannot repeat external outage alerts every 15 minutes, accept available initial/recovery emails; do not purchase a paid plan solely for repeats or add another monitoring provider. Nexus repeats internal CRITICAL alerts every 15 minutes while operational. If Better Stack free lacks SSH/TCP monitoring, use HTTPS external check plus internal SSH alert and document the gap. One transactional email relay is permitted, free-tier preferred; no paid plan without approval.

Notification dimensions are separate: severity, fault state (ACTIVE/RESOLVED), acknowledgement (ACKNOWLEDGED/UNACKNOWLEDGED) and read state (READ/UNREAD). Reading or acknowledging does not resolve an incident. Verified recovery resolves it; recurrence creates a new incident; hysteresis prevents micro-flapping. If backend is unreachable, status is Unknown.

Manual backup-export reminders are completion-based and user-configurable. Due time = last completion + configured interval; if no completion exists, anchor to enable time. Interval changes recalculate immediately. Downtime produces one consolidated overdue WARNING. Clicking Export Completed is an attestation only.

## 9. Data and audit retention owner decisions

- 30-day soft-delete grace period.
- Restore and manual permanent deletion available from Recently Deleted with safeguards and confirmation.
- No percentage-based pause for scheduled retention deletion.
- Backup retention independent from live-data deletion.
- Fully configurable backup retention, while protecting the minimum recovery chain.
- Audit records excluded from automatic deletion; protected manual override plus second confirmation and tombstone.

## 10. Phase 1.1 task scope

Retain all 17 original tasks:
1. Create project repository.
2. Establish Python development environment.
3. Select/provision initial VPS.
4. Establish secure server access.
5. Configure server operating environment.
6. Create modular project structure.
7. Implement configuration management.
8. Implement multi-asset instrument management.
9. Establish database.
10. Implement logging/error handling.
11. Create application controller.
12. Establish initial API endpoints.
13. Build complete frontend shell/dashboard navigation.
14. Configure development, staging and production separation.
15. Establish deployment/startup procedures.
16. Establish automated tests.
17. Run and verify tests.

This consolidated specification adds sequencing and acceptance gates; it does not authorise premature implementation of the later Phase 1 BTC intelligence workflow or later phases. The complete dashboard shell is required in Phase 1.1, but future capabilities remain WIP.

## 11. Pre-deployment verification gates

Before selecting/provisioning infrastructure or enabling dependent services, verify: VPS sizing/pricing and region/latency suitability; same-provider object storage cost and isolation; object-lock/versioning availability; Better Stack free-plan limits; transactional email relay; Chrony/NTP source and leap-policy compatibility. Record source, date, result and fallback for each gate. No purchase or paid subscription without explicit owner approval.

## 12. Acceptance and release governance

Each task must have evidence: code/config/document references, test commands/results, environment and date. Acceptance statements must be objectively testable; phrases such as “works correctly” are insufficient. Use the Testing Guide evidence template and link each result to its requirement and Task Board item.

### Phase 1.1 measurable exit criteria
Phase 1.1 is eligible for owner acceptance only when all applicable criteria below have recorded evidence and no unresolved blocking failure:
1. **Documentation/governance:** all required foundation documents are present, mutually consistent, identify owner decisions versus pending technical choices, and preserve the incomplete V1.0 archival copy with the exact truncation disclosure.
2. **Task completion:** P11-01 through P11-17 each has a verified status or an explicitly owner-approved deferral; every completed task has a commit/config/document reference, environment, dated test or verification evidence, result and reviewer.
3. **Runtime foundation:** the application starts and stops through its documented controller/service procedure; health/liveness and readiness checks return the specified states without exposing secrets; configuration validation rejects invalid required settings.
4. **Database:** PostgreSQL migrations apply cleanly in the target staging environment; database roles and access boundaries are verified; backup/restore and WAL recovery evidence is recorded before any dependent production use.
5. **API:** implemented foundation routes pass schema, authentication/authorization, error-envelope and negative tests; planned routes are clearly labelled planned and are not represented as implemented.
6. **Interface:** all nine main sections are navigable; the persistent header bell opens the separate Notifications page; non-operational pages display WIP states and make no operational data requests or fabricated-data displays.
7. **Instrument/scope integrity:** BTC is the only fully operational initial instrument; any other catalogue entries are explicitly limited to verified basic visibility or WIP; no live-order endpoint or execution capability exists.
8. **Security and environment separation:** secrets are absent from repository/frontend artifacts; access controls, HTTPS, least privilege, environment separation and deployment/rollback procedures pass documented checks.
9. **Time, monitoring and recovery:** Chrony, WAL/archive monitoring, Better Stack free-plan behavior, internal/external alert paths, backup encryption/key recovery and restore procedures pass their documented staging tests; RPO remains explicitly conditional.
10. **DMC production-data gate:** retention, export-before-delete, Recently Deleted restore/early permanent deletion, audit override/tombstone and minimum recovery-chain protection pass staging before substantial operational BTC data is accumulated in production.
11. **Owner sign-off:** evidence is presented to the owner; no milestone or release is considered accepted until the owner confirms it.
12. **Portability and recovery verification:** (a) a second execution of the approved host-bootstrap procedure reports zero configuration changes; (b) a clean rebuild in the approved staging environment reaches health-ready within a measured duration recorded in the evidence; (c) a base-backup/WAL restore and controlled rollback rehearsal completes within 60 minutes, measured from restore start to verified health-ready state; (d) under healthy WAL archiving during the test, the latest recoverable critical-record timestamp is no more than 15 minutes behind the simulated failure point; (e) static inspection finds no provider SDK imports or provider-specific CLI invocation in `backend/`; (f) repository secret scanning reports zero confirmed, unremediated secret exposures in the repository history; and (g) no additional host, provider, paid service or production deployment is used without separate owner approval. If an approved staging environment is unavailable, this criterion remains gated and Phase 1.1 portability acceptance cannot be claimed.

Failed gates block dependent deployment. Staging failures use documented fallback or are escalated when they materially affect security, reliability, cost or owner requirements. No feature is described as operational merely because a UI or API route exists.


## Owner MOBE amendment — 2026-12-10 (supersedes conflicting sequencing language above)

The owner issued an explicit MOBE master order authorizing the complete initial BTC trading-intelligence workflow to proceed now, without routine milestone pauses or the unanimous ChatGPT/Claude/Gemini review gate within this exact scope. This order supersedes earlier sequencing statements that said later Phase 1 BTC intelligence implementation was not yet authorized, including the corresponding limitation in Section 16.

Authorized scope: backend/configuration, verified Hyperliquid-first market-data ingestion, matching Binance BTCUSDC fallback, data-quality/freshness/gap/reconnect controls, PostgreSQL persistence, technical and multi-timeframe analysis, market structure/range/regime detection, reliable derivatives metrics, news/catalysts, signal generation/lifecycle/invalidation, independent risk veto, authenticated/versioned API, frontend integration, health/monitoring, tests, paper trading and staging deployment/verification required to demonstrate a working BTC intelligence system.

Binding source hierarchy: Hyperliquid BTC-USDC is authoritative for signals while healthy. Binance BTCUSDC is fallback-only when Hyperliquid data is stale, unavailable or invalid. Never substitute BTCUSDT, blend venues silently or hide failover. Exact Hyperliquid spot/perpetual instrument identity and matching Binance market type must be confirmed before activating live adapters; the owner has not yet confirmed spot versus perpetual.

Retained boundaries: BTC remains the only initially operational asset; other assets and future modules remain WIP. No live exchange order execution or production trading. No fabricated/unverified data, new provider, paid service, secret committed to GitHub or unrelated scope expansion. Preserve configured-capital separation, independent risk veto, stale-data/clock suppression, DMC production-data safeguards and infrastructure portability. The MOBE waiver applies only to this BTC-system order and does not waive these substantive safeguards.

Implementation and owner acceptance are separate: the system is not operational until end-to-end staging evidence demonstrates correct instrument identity, fresh source-labelled market data, persistence, analysis/signals, risk gating, failover/failback, secure frontend integration and sustained health. See HIST-20261210-004/005/006, APR-011, DEC-021/022, TD-032/033 and the MOBE section of TASK_BOARD.md.
