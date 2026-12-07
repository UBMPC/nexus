# Nexus Open Questions and Gates

This register tracks unresolved choices and dependencies. A question remains open until supported evidence and the required decision/approval are recorded. Do not silently convert a pending item into an owner decision.

| ID | Question / dependency | Current status | Gate / next action |
|---|---|---|---|
| Q-001 | Has OVHcloud completed processing and delivered the VPS-3? | Pending in last recorded status | Verify delivery in OVH control panel/email before changing P11-03 from pending |
| Q-002 | What is the approved encryption-key custodian and exact offline recovery-copy location/form? | Owner confirmation required | Resolve before backup implementation under P11-09 |
| Q-003 | Are GitHub secret scanning and push protection available and enabled for this public repository? | Not yet verified in recorded evidence | Verify before P11-14 acceptance; record equivalent scan if unavailable |
| Q-004 | Is object-lock available in the selected same-provider storage, and at what cost? | Pending verification | Verify availability/cost; no extra paid service without approval |
| Q-005 | What exact exchange/contract market-data source will be used? | Not fixed | Evaluate reliability, coverage, terms and costs within approved scope |
| Q-006 | What are Better Stack free-plan feature limits for selected monitoring? | Pending verification | Verify current free-tier limits; do not upgrade or add another provider |
| Q-007 | Which transactional email relay and design should be selected? | Pending review/decision | Free tier preferred; no paid plan without explicit owner approval |
| Q-008 | Which Chrony/NTP sources and leap policy will be configured? | Pending setup | Verify at server setup; Chrony remains sole clock discipliner |
| Q-009 | What exact modular project structure is approved for P11-06? | Proposal prepared; review pending | Review [P11-06 proposal](P11-06_MODULAR_STRUCTURE_PROPOSAL.md) under unanimous ChatGPT/Claude/Gemini design review and separate owner decision/approval; do not create empty/future modules |
| Q-010 | When will approved staging be available for restore/portability rehearsal? | Gated | No extra host or paid resource without separate owner approval; do not claim RPO/RTO rehearsal complete without evidence |

## Closure format

For each question, record:
- Evidence gathered and date
- Alternatives considered
- Technical recommendation
- Owner decision if required
- Review/approval gate and result
- Implementation/verification evidence
- Status and links to the decision/history entry

When resolved, move it to a dated **Resolved questions** section below rather than deleting its history.
