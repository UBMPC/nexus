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

## Recovery
Document backup creation, off-VPS transfer, encryption/key custody, WAL archive freshness, chain validation, restore procedure, RPO limitations and restore-drill evidence. Loss of client-side encryption keys is a recovery failure; key recovery must be tested.
