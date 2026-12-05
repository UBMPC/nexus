# Deployment Guide — Cloud/VPS First

## Constraints
- Nexus runtime is cloud-hosted and continuous; the owner's browser/device is only a client/admin interface.
- No local-device development or runtime dependency is required.
- No paid subscription, VPS purchase, additional cloud provider or extra service without explicit approval.
- Same provider for VPS and off-VPS backup object storage.
- Dev, staging and production are separated. Never experiment directly on production.

## Python environment and dependency installation
- The supported Python minor line is pinned in `.python-version`; `pyproject.toml` declares the compatible minimum.
- `uv.lock` is committed and is the authoritative exact dependency resolution.
- CI must run `uv lock --check` and `uv sync --locked --all-groups --no-build`; stale or missing lock state is a failure.
- Runtime deployment installs only production dependencies with `uv sync --locked --no-dev --no-build`. Never resolve or upgrade dependencies during production startup.
- Pin the `uv` tool version in the deployment image/procedure to the version recorded in the development-environment document.
- Dependency updates are deliberate reviewed changes to `pyproject.toml` and `uv.lock`, followed by CI and vulnerability audit.

## Pre-provisioning verification gates
Record source, check date, result and fallback for:
1. VPS provider/region, network path/latency to chosen public market-data endpoints, reliability, CPU/RAM/disk/bandwidth and total cost.
2. Same-provider object storage pricing, region, access controls and isolation.
3. Object-lock availability; if absent, document versioning/deletion-denied credential fallback.
4. Better Stack free-plan checks and alert limits.
5. Transactional email relay availability/limits.
6. Chrony source availability and consistent leap/smear policy.

## Secure baseline
- Supported minimal server OS; security updates.
- Dedicated non-root service identities and least-privilege access.
- SSH key-based access, restricted firewall and administrative audit logging.
- HTTPS for private dashboard; secure authentication.
- Secrets outside repository and frontend bundle.
- GitHub production deployment credentials, production environment secrets and any production deployment workflow are not authorized; each requires separate explicit owner approval.
- PostgreSQL network access restricted; separate roles and least privilege.
- Chrony sole clock discipliner.
- Persistent storage, disk monitoring, health checks and restart policy.

## Deployment sequence
1. Provision only after required owner approval for any cost.
2. Harden OS and verify time/security.
3. Establish development/staging first.
4. Deploy database/migrations and application services.
5. Run smoke, integration, security and recovery tests.
6. Record evidence and obtain owner milestone confirmation.
7. Promote only reviewed, tested artifacts to production with rollback plan.
8. Do not accumulate substantial operational BTC data until full DMC safeguards pass staging.

## Repeatable deployment and portability
- Keep provider-neutral application code separate from host/provider-specific definitions under `deployment/`.
- Store non-secret OS baseline, service-unit templates, time-sync and firewall configuration, deployment scripts and environment templates in Git. Never commit production values or secrets. Treat hostnames, IP addresses, bucket/object-storage endpoints, account identifiers and monitoring heartbeat URLs as sensitive infrastructure details: use placeholders in public templates and keep actual values in protected runtime configuration outside the repository.
- Before P11-14 acceptance, verify and record the availability and enabled state of GitHub secret scanning and push protection for this public repository. A scanner result must have zero confirmed, unremediated secret exposures; false positives must be reviewed rather than treated as leaks. Do not assume a setting is enabled merely because it is available.
- The host bootstrap/deployment procedure must be idempotent: repeated execution should converge safely on the documented baseline rather than create duplicate or unsafe state. Acceptance evidence includes running the procedure twice on the same approved staging host and showing that the second run reports zero configuration changes.
- Use the committed `uv.lock` and pinned runtime/tool versions. Production deployment installs locked runtime dependencies only; it must not resolve or upgrade dependencies during startup.
- Prefer standard Linux/PostgreSQL/systemd interfaces. Provider-specific APIs are permitted only behind isolated deployment/backup adapters and must have a documented replacement path.
- Use the authenticated versioned API for all external clients. Do not expose PostgreSQL directly to websites or client applications.
- Provider migration sequence: prepare and harden replacement host; verify time sync and access controls; deploy compatible application/runtime; restore a verified base backup and complete required WAL chain; validate schema, data integrity, health, market-data connections and risk behavior; perform controlled DNS/traffic cutover with rollback; retain the old host until owner-confirmed validation.
- Rehearse migration/recovery only in an owner-approved staging environment and record duration/data-loss evidence against approved RTO/RPO. Do not provision another host or incur cost for the rehearsal without separate owner approval. If no suitable staging environment is approved or available, mark the rehearsal as gated and do not claim portability acceptance. A second-provider rehearsal requires separate approval. No second provider or additional service is authorized by this portability requirement.

## Recovery
Document backup creation, off-VPS transfer, encryption/key custody, WAL archive freshness, chain validation, restore procedure, RPO limitations and restore-drill evidence. The minimum usable recovery chain is the most recent verified base backup covering the protected point-in-time recovery window plus every subsequent WAL segment required to restore to each protected recovery point through the latest successfully archived position. No retention or deletion operation may remove a base backup or WAL segment required by that chain. Loss of client-side encryption keys is a recovery failure; key recovery must be tested. The key custodian and exact offline recovery-copy location remain to be confirmed by the owner before P11-09.
