# Changelog

All notable project changes are recorded here. Dates are UTC.

## 2026-12-05 — Phase 1.1 documentation foundation
- Preserved original V1.0 master blueprint unchanged at `docs/MASTER_BLUEPRINT_V1.0.md`.
- Added consolidated V1.1 blueprint reflecting unanimous design review and recorded owner decisions.
- Added architecture, roadmap, task board, technical decisions, API, data dictionary, testing and deployment documentation.
- Work is on branch `phase-1.1/docs-foundation`; no application code or infrastructure has been implemented by this documentation change.
- Initial documentation status remains subject to owner review and milestone confirmation.

## 2026-12-05 — Phase 1.1 review corrections
- Clarified that Master Approval covers controlled Phase 1.1 execution only, subject to dependencies, verification gates and owner confirmation; owner-return approval remains required for purchases, paid services, additional providers and production deployment.
- Disclosed that the preserved V1.0 archival copy ends mid-sentence in Section 16 at “The mi”; no missing text was reconstructed and no complete original source was verified.
- Added DMC export formats, deletion granularities, managed categories and explicit separation of audit records from system/diagnostic logs.
- Distinguished connected wallet actual balance from manually configured trading capital in risk, API and data documentation.
- Added measurable Phase 1.1 exit criteria, planned DMC/backup-reminder API groups, protected DMC invariants and WAL alert-latency staging tests.
- Claude and Gemini independently agreed with the eight-item correction set; this update is documentation-only and does not implement application functionality or authorise production deployment.
