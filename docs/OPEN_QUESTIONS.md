# Nexus Open Questions and Gates

This register tracks unresolved choices and dependencies. A question remains open until supported evidence and the required decision/approval are recorded. Do not silently convert a pending item into an owner decision.

| ID | Question / dependency | Current status | Gate / next action |
|---|---|---|---|
| Q-001 | Verify the purchased Contabo VPS exact datacenter and same-provider storage/backup options | Partially resolved; VPS connected and baseline inspected | Ubuntu 24.04.5, Nginx and HTTPS frontend-only staging are verified. Exact datacenter, latency suitability and same-provider object-storage availability/cost remain pending before backup provisioning decisions. See HIST-20261208-002 and HIST-20261210-007. |
| Q-002 | What is the approved encryption-key custodian and exact offline recovery-copy location/form? | Owner confirmation required | Resolve before backup implementation under P11-09 |
| Q-003 | Are GitHub secret scanning and push protection available and enabled for this public repository? | Not yet verified in recorded evidence | Verify before P11-14 acceptance; record equivalent scan if unavailable |
| Q-004 | Is object-lock available in the selected same-provider storage, and at what cost? | Pending verification | Verify availability/cost; no extra paid service without approval |
| Q-005 | Which Hyperliquid BTC instrument type does the owner trade, and which matching Binance BTCUSDC market type should be the fallback? | **Resolved — BTC-USDC perpetual futures** (owner confirmed in conversation, 2026-12-10) | Use Hyperliquid BTC perpetual (`BTC`, native perp API) as primary and Binance USDⓈ-M BTCUSDC perpetual (`BTCUSDC`, `/fapi`) as fallback. Spot feeds and BTCUSDT are prohibited. See HIST-20261210-009. |
| Q-006 | What are Better Stack free-plan feature limits for selected monitoring? | Pending verification | Verify current free-tier limits; do not upgrade or add another provider |
| Q-007 | Which transactional email relay and design should be selected? | Pending review/decision | Free tier preferred; no paid plan without explicit owner approval |
| Q-008 | Which Chrony/NTP sources and leap policy will be configured? | Pending setup | Verify at server setup; Chrony remains sole clock discipliner |
| Q-009 | May the proposed P11-06 modular project structure be implemented? | Blocked pending review gates | Owner approved the proposed structure only. ChatGPT review, Claude review of the actual changed files, Gemini review and unanimous agreement remain required; applicable implementation authorization remains separate. Do not implement yet. |
| Q-010 | When will an approved staging environment be available for restore/portability rehearsal? | Gated | No extra host or paid resource without separate owner approval; do not claim RPO/RTO rehearsal complete without evidence |
| Q-011 | When should `nexus.ubmpc.com` be created/configured? | Resolved — configured for frontend-only staging | Spaceship DNS points `nexus.ubmpc.com` to the Contabo VPS; Nginx serves the static frontend over Let's Encrypt HTTPS. Keep separate from the existing `ubmpc.com` website. Backend API routing remains pending. See HIST-20261210-001/007. |
| Q-012 | When is owner VPS connection required? | Resolved for initial staging setup; Tabby SSH access established | Owner connected through Tabby and completed frontend staging setup. Request further Tabby commands only when backend/PostgreSQL deployment concretely requires them; never request credentials in chat. See HIST-20261209-001 and HIST-20261210-007. |
| Q-013 | Complete and verify automatic frontend staging deployment setup | Resolved — first automated deployment verified | Dedicated `nexus-deploy` account/key, out-of-band ECDSA host-key verification and GitHub repository secret/variables are complete; `NEXUS_STAGING_DEPLOY_ENABLED=true`. Frontend run #160 passed the separate `deploy-staging` job and HTTPS verification. Backend deployment is separate. See HIST-20261210-007. |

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


## Resolved questions

- **Q-005 — BTC market type:** Owner confirmed the traded instrument is the Hyperliquid BTCUSDC perpetual futures market, not spot. The matching fallback is Binance USDⓈ-M BTCUSDC perpetual. The existing `BTC` Hyperliquid perp coin and Binance `/fapi` BTCUSDC mapping therefore match the owner's stated market type. This resolves the former provisional mapping gate; real exchange response and failover verification remain pending. Recorded in HIST-20261210-009.
