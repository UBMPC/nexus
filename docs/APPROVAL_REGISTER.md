# Nexus Approval and Review Register

Records design reviews, owner authorizations and the exact scope of each approval. A discussion, recommendation, AI agreement, owner decision, Master Approval, implementation, verification and owner acceptance are distinct events.

## Standing governance

- Owner is final authority.
- Material designs follow the established ChatGPT/Claude/Gemini review process and require unanimous agreement where specified.
- Separate owner Master Approval is required where specified; AI agreement does not substitute for owner approval.
- Existing Phase 1.1 Master Approval covers controlled execution of the Phase 1.1 task sequence only, subject to dependencies, verification gates, safeguards and owner milestone confirmation.
- Purchases, paid subscriptions, additional providers and production deployment requiring approval return to the owner.
- ChatGPT consolidates routine technical differences; owner should not be asked to arbitrate minor engineering disagreements.

## Recorded approvals and milestones

| ID | Date | Subject | Record/status | Scope |
|---|---|---|---|---|
| APR-001 | Before Phase 1.1 execution; exact date per source record | Phase 1.1 Master Approval | Owner authorization recorded in Master Blueprint | Controlled Phase 1.1 task sequence only; not blanket production/later-phase authorization |
| APR-002 | 2026-12-04 | OVHcloud VPS-3 price basis | Owner accepted $14.50/month price basis | Price acceptance alone was not purchase approval; purchase later separately made |
| APR-003 | 2026-12-04 to 2026-12-05 | Monitoring and notification design choices | Owner decisions recorded in technical context | Better Stack free tier, internal 15-minute repeats, bell-based notifications, one relay in principle; implementation still subject to applicable gates |
| APR-004 | 2026-12-04 | Data deletion/recovery choices | Owner decisions recorded | 30-day soft delete, Recently Deleted, retention behavior and independent backup retention |
| APR-005 | 2026-12-05 | Infrastructure portability | Owner-approved after design-level review | Provider-neutral core and isolated deployment definitions; no second provider, extra paid resource or production deployment authorization |
| APR-006 | 2026-12-05 | Public repository visibility | Owner-selected | Repository deliberately made public so Claude could access it; maintain secret/infrastructure hygiene |
| APR-007 | 2026-12-07 | Documentation-record system | Explicit owner master order | Unanimous review bypassed for this documentation-system change only. No unrelated implementation or approval gates waived. |

## Evidence and limitations

- P11-01 and P11-02 are marked Owner Accepted in [TASK_BOARD.md](TASK_BOARD.md), with PR/commit evidence recorded there.
- Infrastructure portability PR #3 was merged following its review process, as recorded in project context and task documentation.
- The repository's latest main commit must be checked live before using it as current evidence.
- Historical dates are shown only where available in the project record; do not invent missing approval timestamps or AI review transcripts.
- Future entries must link to the exact PR, commit, review or owner message evidence where available.

## Approval entry template

### APR-XXX — Title
- **Date:**
- **Decision owner:**
- **Reviewers and individual verdicts:**
- **Unanimous result (if required):**
- **Owner authorization:**
- **Exact authorized scope:**
- **Explicit exclusions:**
- **Evidence/links:**
- **Status:** proposed / approved / implemented / verified / owner-accepted / superseded


| APR-008 | 2026-12-07 | P11-06 modular project structure proposal | Owner approved in chat; unanimous technical review still pending | Owner approval applies to the proposal in [PR #5](https://github.com/UBMPC/nexus/pull/5). It does not waive the standing unanimous ChatGPT/Claude/Gemini design-review gate or separately authorize implementation before that gate is satisfied. |


### REV-20261209-001 — ChatGPT review of P11-06 modular structure
- **Date:** 2026-12-09
- **Reviewer:** ChatGPT
- **Verdict:** AGREE WITH CONDITIONS
- **Scope reviewed:** Full proposal in PR #5, existing `pyproject.toml`, architecture document and Python tooling baseline.
- **Conditions:** Reconcile conceptual feature inventory in ARCHITECTURE.md with the proposal's deliberate deferral of feature packages; explicitly configure and verify backend import/discovery paths across pytest, Ruff and mypy when modules are introduced; preserve `package = false` absent demonstrated need; add enforceable import-boundary checks only when real modules exist.
- **Unanimous result:** Not established. Claude and Gemini reviews remain outstanding.
- **Owner authorization:** Owner approval of the proposal is already recorded in APR-008; this review does not grant implementation authorization.
- **Status:** One reviewer agrees conditionally; P11-06 remains blocked pending the remaining independent reviews and unanimous agreement.
- **Evidence:** [PR #5](https://github.com/UBMPC/nexus/pull/5); [HIST-20261209-001](PROJECT_HISTORY.md).
