# UBMPC Nexus Architecture

## System shape
Private browser-based Nexus Terminal → HTTPS API (FastAPI) → application/service layer → PostgreSQL. Background services handle market-data ingestion, scheduled processing, monitoring and backup tasks independently of the browser. BTC is the only initially operational instrument.

## Layers and boundaries
- **Frontend:** React + TypeScript + Vite. Nine main sections; shared WIP placeholder; persistent header notification bell opens a separate Notifications page.
- **API/controller:** FastAPI routes, Pydantic request/response validation, authentication and application orchestration.
- **Domain services:** instruments, market data, intelligence, news, derivatives, signals, risk, research/paper trading, notifications and monitoring. Implement only approved Phase 1.1 foundation; later functionality remains WIP.
- **Persistence:** PostgreSQL with Alembic migrations. UTC timestamps. Explicit environment separation.
- **Workers:** managed services/systemd and scheduler initially. Add queue infrastructure only with evidence and documented approval.
- **Operations:** health checks, structured logs, backup/WAL archive, time integrity, external and internal monitoring.

## Hard boundaries
1. Market data is separate from analysis.
2. Signal generation is separate from signal presentation.
3. Risk engine is independent and has veto authority.
4. Placeholder pages cannot subscribe to live market feeds.
5. Stale data or untrusted time suppresses actionable signals.
6. Production and staging are isolated; unverified changes never silently promote.
7. Secrets remain outside Git and frontend bundles.
8. No exchange order execution in Phase 1.

## Hosting and resilience
Cloud VPS from Day 1. Same provider for VPS and off-VPS object backup storage; separate backup project/account boundary where possible without another subscription. No second cloud provider. Dev/staging/prod separation is mandatory. Staging may share host only if isolation/resource controls are proven safe.

## Infrastructure independence and portability
- Nexus core application/domain logic remains provider-neutral; no provider SDK or provider-specific CLI dependency in core services.
- Host/provider-specific provisioning and operating-system configuration live in replaceable deployment definitions, separate from backend/domain code.
- Use compatible standard Linux, PostgreSQL + Alembic and systemd-managed services. Keep deployment reproducible and idempotent using locked dependencies and version-controlled non-secret configuration.
- Object storage is accessed through a replaceable adapter; use S3 compatibility where available from the approved same provider, without introducing another provider solely for compatibility.
- All clients use the authenticated, versioned API. No website, mobile or desktop client connects directly to PostgreSQL.
- Runtime secrets, production data, backup artifacts and encryption keys stay outside the public GitHub repository. Hostnames, IP addresses, bucket endpoints, account identifiers and monitoring heartbeat URLs are also treated as sensitive and omitted from public templates. GitHub stores reviewed code and non-secret deployment definitions, not production state or the sole recovery trust anchor.
- GitHub production deployment credentials, production environment secrets and any production deployment workflow are not authorized without separate explicit owner approval.
- Provider migration is a rehearsed restore-and-cutover procedure with integrity checks, rollback and measured RPO/RTO evidence. It must not require rewriting core application logic.
- This principle does not authorize another provider, paid service, multi-cloud, active-active deployment or future client implementation.

## Database and recovery
PostgreSQL + Alembic. Base backups and WAL/PITR; owner-selected critical-record RPO target ≤15 minutes is conditional, not guaranteed during provider/VPS/archive failure. Client-side encryption; keys outside provider/VPS; tested key recovery. Protect minimum viable backup + WAL chain.

## Time
Chronyd sole clock discipliner. Multiple independent sources, consistent leap policy, health telemetry and staging verification. Store UTC; configurable display timezone.

## Monitoring
Better Stack free plan; no paid repeat-alert upgrade and no second provider. Internal critical alerts repeat every 15 minutes while operational. Dedicated Notifications page via header bell, not a tenth main navigation item.

## Architecture change process
Document material changes in TECHNICAL_DECISIONS.md with rationale, security/reliability/cost/scope impact, alternatives, tests and required approvals. Resolve routine choices without repeated owner escalation.
