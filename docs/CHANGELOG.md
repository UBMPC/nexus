# Changelog

All notable project changes are recorded here. Dates are UTC.

## 2026-12-05 — Nexus portability principle approved
- Owner approved the infrastructure-independence and portability principle following unanimous independent ChatGPT, Claude and Gemini design agreement.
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
- Clarified the recovery objective from the owner's 2026-12-04 decision: maximum 1-hour RTO is an owner-approved target, measured through restore drills and not an unconditional provider-wide-failure guarantee.
- Claude and Gemini independently agreed with the Python 3.13, uv and GitHub-hosted runner proposal; Claude's additional hardening corrections were incorporated.
- Began reproducible dependency manifest, lockfile generation, cloud CI and dependency-audit setup on `phase-1.1/p11-02-cloud-python-env`.
- First hosted run completed Python installation, dependency sync, Ruff, mypy, pytest and pip-audit successfully; it generated the initial lockfile artifact, which was committed to the project branch as `uv.lock`.
- A one-time narrowly scoped write job committed the first generated lockfile to the project branch, then was removed. The final workflow requires `uv lock --check` and uses read-only `contents: read` permissions.
- Implementation CI run #32 passed on commit `04be421dce41443c00bfa2964f7f5cd9d4867fc6` (run ID `47462949655`): Python 3.13.18; `uv lock --check`; wheel-only locked sync; Ruff lint/format; strict mypy; pytest (1 passed); pip-audit (no known vulnerabilities).
- No VPS, paid service, additional provider or production infrastructure was provisioned.

## 2026-12-05 — P11-02 accepted and merged
- Claude, Gemini and ChatGPT independently agreed that the P11-02 implementation is technically acceptable. Claude's C1–C5 corrections and additional hardening recommendations were incorporated; Gemini's remaining observations were assessed as non-blocking.
- Final PR-head CI run #35 passed (run ID `47463581286`) on `be105be1556e0d81542b74ba4f64c42fa4810f99`.
- The owner accepted the P11-02 milestone and approved merging PR #2.
- PR #2, “P11-02: cloud Python development environment”, was squash-merged to `main` at commit `f90ffb3954c4c78bc78beedda43a34de832ac679`.
- P11-02 is now Owner Accepted. This merge does not provision a VPS, authorise purchases or paid services, deploy production, or expand Phase 1.1 scope.
