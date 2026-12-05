# Changelog

All notable project changes are recorded here. Dates are UTC.

## 2026-12-04 — Recovery time objective confirmed
- The owner approved a maximum 1-hour Recovery Time Objective (RTO). It is measured through restore drills and is not an unconditional guarantee during provider-wide failure or circumstances outside system control.

## 2026-12-05 — Nexus portability principle approved
- Owner approved the infrastructure-independence and portability principle after design-level technical review. This records the owner's approval of the principle, not unanimous approval of the subsequent PR #3 document diff.
- Added provider-neutral core, isolated deployment definitions, repeatable/idempotent deployment, standard PostgreSQL/Alembic portability, authenticated API boundary, external production-state/secrets custody and rehearsed migration/recovery requirements.
- Preserved the existing same-provider VPS/object-storage constraint, Phase 1.1 scope, RPO/RTO conditions and separate approval requirements for purchases, additional providers, paid services and production deployment.
- No implementation, provider account, VPS, service, purchase or production deployment was authorized by this documentation decision.

## 2026-12-05 — Phase 1.1 review corrections
- Clarified that Master Approval covers controlled Phase 1.1 execution only, subject to dependencies, verification gates and owner confirmation; owner-return approval remains required for purchases, paid services, additional providers and production deployment.
- Disclosed that the preserved V1.0 archival copy ends mid-sentence in Section 16 at “The mi”; no missing text was reconstructed and no complete original source was verified.
- Added DMC export formats, deletion granularities, managed categories and explicit separation of audit records from system/diagnostic logs.
- Distinguished connected wallet actual balance from manually configured trading capital in risk, API and data documentation.
- Added measurable Phase 1.1 exit criteria, planned DMC/backup-reminder API groups, protected DMC invariants and WAL alert-latency staging tests.
- Claude and Gemini independently agreed with the eight-item correction set; this update did not implement application functionality or authorise production deployment.

## 2026-12-05 — P11-02 cloud Python environment started
- Selected Python 3.13, uv and GitHub-hosted runners as the P11-02 technical baseline; implementation evidence is recorded separately from owner acceptance.
- Began reproducible dependency manifest, lockfile generation, cloud CI and dependency-audit setup on `phase-1.1/p11-02-cloud-python-env`.
- First hosted run completed Python installation, dependency sync, Ruff, mypy, pytest and pip-audit successfully; it generated the initial lockfile artifact, which was committed to the project branch as `uv.lock`.
- A one-time narrowly scoped write job committed the first generated lockfile to the project branch, then was removed. The final workflow requires `uv lock --check` and uses read-only `contents: read` permissions.
- Implementation CI run #32 passed on commit `04be421dce41443c00bfa2964f7f5cd9d4867fc6` (run ID `47462949655`): Python 3.13.18; `uv lock --check`; wheel-only locked sync; Ruff lint/format; strict mypy; pytest (1 passed); pip-audit (no known vulnerabilities).
- No VPS, paid service, additional provider or production infrastructure was provisioned.

## 2026-12-05 — P11-02 accepted and merged
- The owner accepted the P11-02 milestone. Reviewer attribution is not used as acceptance evidence in this entry; the hosted CI result and owner acceptance are recorded separately.
- Final PR-head [CI run #35](https://github.com/UBMPC/nexus/actions/runs/47463581286) passed (run ID `47463581286`) on `be105be1556e0d81542b74ba4f64c42fa4810f99`.
- On 2026-12-05, the owner replied “ok” to the explicit request to accept P11-02 and approve merging PR #2; that reply is the recorded owner acceptance and merge approval.
- PR #2, “P11-02: cloud Python development environment”, was squash-merged to `main` at [commit `f90ffb3954c4c78bc78beedda43a34de832ac679`](https://github.com/UBMPC/nexus/commit/f90ffb3954c4c78bc78beedda43a34de832ac679).
- P11-02 is now Owner Accepted. This merge does not provision a VPS, authorise purchases or paid services, deploy production, or expand Phase 1.1 scope.
