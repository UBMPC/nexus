# Phase 1.1 Task Board

Status vocabulary: **Not Started**, **In Progress**, **Blocked**, **Ready for Verification**, **Verified**, **Owner Accepted**. Do not mark work complete without evidence and owner confirmation.

| ID | Task | Current status | Acceptance evidence |
|---|---|---|---|
| P11-01 | Repository and documentation foundation | In Progress | V1.1 authority/scope wording; explicit V1.0 truncation provenance; DMC formats/categories/granularity; configured trading-capital distinction; measurable acceptance criteria; cross-document consistency; review verdicts and branch/commit links |
| P11-02 | Cloud Python development environment | Not Started | Reproducible environment and dependency lock/manifest; no local-device dependency |
| P11-03 | Select/provision initial VPS | Not Started | Verified provider/region/spec/cost/latency gate; no purchase without approval |
| P11-04 | Secure server access | Not Started | SSH policy, key access, least privilege, tested recovery |
| P11-05 | Server operating baseline | Not Started | Firewall, updates, time sync, storage, monitoring and health checks |
| P11-06 | Modular project structure | Not Started | Approved structure; no unnecessary empty/future modules |
| P11-07 | Configuration management | Not Started | Validated config, safe defaults, secret separation |
| P11-08 | Multi-asset instrument management | Not Started | Structured IDs; BTC operational boundary; other instruments clearly non-operational |
| P11-09 | PostgreSQL and migrations | Not Started | Roles, schema, Alembic migrations and staging restore test |
| P11-10 | Logging and error handling | Not Started | Structured logs, redaction, correlation and tested failure paths |
| P11-11 | Application controller | Not Started | Lifecycle, configuration, dependency and health orchestration |
| P11-12 | Initial API endpoints | Not Started | Versioned, validated, authenticated endpoints and API tests |
| P11-13 | Complete frontend shell | Not Started | Nine navigable sections, responsive shell, WIP boundaries, bell-to-notifications page |
| P11-14 | Environment separation | Not Started | Dev/staging/prod isolation and promotion controls |
| P11-15 | Deployment/startup procedures | Not Started | Reproducible deploy, systemd startup/recovery, rollback and runbook |
| P11-16 | Automated tests | Not Started | Backend/frontend test suites and CI or equivalent repeatable runner |
| P11-17 | Run and verify tests | Not Started | Dated results, failed tests resolved or explicitly gated |

## Documentation acceptance checks for P11-01
- V1.0 archival copy remains unchanged and its truncation is disclosed in V1.1 as Section 16 ending mid-sentence at “The mi”; no missing text is reconstructed.
- V1.1 states that Master Approval covers controlled Phase 1.1 execution only and identifies owner-return gates for purchases, paid services, additional providers and production deployment.
- DMC export formats, deletion granularities and distinct data categories are explicit and consistent across V1.1, Technical Decisions and Data Dictionary.
- Configured trading capital is distinguished from connected wallet actual balance in V1.1, Data Dictionary and API contract.
- Phase 1.1 exit criteria are measurable and use the Testing Guide evidence template.
- Gemini and Claude review verdicts and any conditions are recorded; no review access failure is treated as a technical objection.

## Blocking gates
- No production BTC data accumulation before full DMC safeguards pass staging.
- No dependent deployment until infrastructure, time, backup and security verification gates are documented.
- No paid subscriptions, second cloud provider or purchase without explicit approval.
- No production deployment of unverified changes.
