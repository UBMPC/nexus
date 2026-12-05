# Changelog

All notable project changes are recorded here. Dates are UTC.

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
- Final strict post-lock CI passed at commit `b171f105e0891bbf078775a2c160e98a8ba5ea0a` (run #25): Python 3.13, `uv lock --check`, wheel-only locked sync, Ruff, strict mypy, pytest and pip-audit.
- No VPS, paid service, additional provider or production infrastructure was provisioned.
