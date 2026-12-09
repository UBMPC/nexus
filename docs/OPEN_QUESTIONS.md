# Nexus Open Questions and Gates

This register tracks unresolved choices and dependencies. A question remains open until supported evidence and the required decision/approval are recorded. Do not silently convert a pending item into an owner decision.

| ID | Question / dependency | Current status | Gate / next action |
|---|---|---|---|
| Q-001 | Verify the purchased Contabo VPS datacenter/region details, current service state and provider-specific storage/backup options | Partially resolved; server purchased and credentials received | Confirm exact datacenter, current server state, latency suitability and same-provider object-storage options/cost before provisioning decisions. No connection or server configuration has occurred. See HIST-20261208-002. |
| Q-002 | What is the approved encryption-key custodian and exact offline recovery-copy location/form? | Owner confirmation required | Resolve before backup implementation under P11-09 |
| Q-003 | Are GitHub secret scanning and push protection available and enabled for this public repository? | Not yet verified in recorded evidence | Verify before P11-14 acceptance; record equivalent scan if unavailable |
| Q-004 | Is object-lock available in the selected same-provider storage, and at what cost? | Pending verification | Verify availability/cost; no extra paid service without approval |
| Q-005 | Which Hyperliquid BTC instrument type does the owner trade (perpetual BTC or spot BTC/USDC), and which matching Binance BTCUSDC market type should be the fallback? | Source hierarchy fixed; exact spot/perpetual identity awaiting owner clarification | Do not activate or deploy the adapter against an assumed contract type. Hyperliquid BTC perpetual uses coin `BTC`; Hyperliquid BTC/USDC spot maps to a distinct spot asset. Match Binance spot/futures feed accordingly. |
| Q-006 | What are Better Stack free-plan feature limits for selected monitoring? | Pending verification | Verify current free-tier limits; do not upgrade or add another provider |
| Q-007 | Which transactional email relay and design should be selected? | Pending review/decision | Free tier preferred; no paid plan without explicit owner approval |
| Q-008 | Which Chrony/NTP sources and leap policy will be configured? | Pending setup | Verify at server setup; Chrony remains sole clock discipliner |
| Q-009 | May the proposed P11-06 modular project structure be implemented? | Blocked pending review gates | Owner approved the proposed structure only. ChatGPT review, Claude review of the actual changed files, Gemini review and unanimous agreement remain required; applicable implementation authorization remains separate. Do not implement yet. |
| Q-010 | When will an approved staging environment be available for restore/portability rehearsal? | Gated | No extra host or paid resource without separate owner approval; do not claim RPO/RTO rehearsal complete without evidence |
| Q-011 | When should `nexus.ubmpc.com` be created/configured? | Deferred; not created | Notify the owner when a prepared application deployment genuinely requires DNS. Keep it separate from the existing `ubmpc.com` website; do not create records prematurely. |
| Q-012 | When is owner VPS connection required? | Deferred; no connection yet | Notify the owner when a concrete server task requires access, with exact steps. No SSH/VNC session or server configuration has occurred; do not request credentials in chat. |
| Q-013 | Complete and verify automatic frontend staging deployment setup | In Progress | In Tabby, create the dedicated `nexus-deploy` account and SSH key, compare the ECDSA host-key fingerprint out of band, then add the GitHub Actions repository secret/variables documented in `VPS_STAGING_DEPLOYMENT.md`. Keep deployment disabled until complete; verify the first successful CI-gated deployment and HTTPS check. This authorization is staging-only. |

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


## MOBE-authorized BTC system execution — 2026-12-10
The owner has authorized end-to-end implementation within the initial BTC intelligence scope. Do not treat the previous P11-06/P11-09/P11-11/P11-12 review/approval gates as reasons to pause this exact workstream. Technical decisions may be made and documented as implementation proceeds, provided they preserve owner constraints. External dependencies (VPS access, credentials, DNS, provider terms, live account/venue verification) remain genuine operational dependencies and must be surfaced only when they materially block progress. Live exchange order execution remains out of scope.
