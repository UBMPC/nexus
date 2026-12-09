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
| APR-002 | 2026-12-04 | Historical OVHcloud VPS-3 price basis | Owner accepted the quoted $14.50/month price basis at the time | The OVH order was subsequently cancelled and is not the purchased host. This historical price acceptance did not authorize the Contabo purchase; the actual Contabo purchase is separately recorded in APR-008. |
| APR-003 | 2026-12-04 to 2026-12-05 | Monitoring and notification design choices | Owner decisions recorded in technical context | Better Stack free tier, internal 15-minute repeats, bell-based notifications, one relay in principle; implementation still subject to applicable gates |
| APR-004 | 2026-12-04 | Data deletion/recovery choices | Owner decisions recorded | 30-day soft delete, Recently Deleted, retention behavior and independent backup retention |
| APR-005 | 2026-12-05 | Infrastructure portability | Owner-approved after design-level review | Provider-neutral core and isolated deployment definitions; no second provider, extra paid resource or production deployment authorization |
| APR-006 | 2026-12-05 | Public repository visibility | Owner-selected | Repository deliberately made public so Claude could access it; maintain secret/infrastructure hygiene |
| APR-007 | 2026-12-07 | Documentation-record system | Explicit owner master order | Unanimous review bypassed for this documentation-system change only. No unrelated implementation or approval gates waived. |
| APR-008 | 2026-12-07 | Contabo VPS purchase | Owner completed purchase; credentials received | Records the actual purchased server only. Does not authorize extra hosts/services, application deployment, production credentials or bypass server-security and implementation gates. The earlier OVH order was cancelled. See HIST-20261208-002. |
| APR-009 | 2026-12-10 | Automatic frontend-only staging deployment | Owner approved in chat | Authorizes a GitHub Actions workflow to publish the active P11-13 frontend branch to the existing public staging URL after all frontend CI/browser checks pass and after one-time dedicated non-root SSH setup. Explicitly excludes PR merge/acceptance, backend, production credentials, production deployment and live trading. Setup and first deployment remain pending. See HIST-20261210-002 and `docs/VPS_STAGING_DEPLOYMENT.md`. |
| APR-010 | 2026-12-10 | BTC market-data source hierarchy | Explicit owner MOBE order in chat | Approves the source hierarchy: Hyperliquid BTC-USDC is authoritative for primary market data and all trading signals; Binance BTCUSDC is fallback-only; its spot/perpetual market type must match the selected Hyperliquid instrument and is pending confirmation for stale, unavailable or invalid Hyperliquid data. No Binance BTCUSDT substitution and no silent blending. MOBE waives unanimous ChatGPT/Claude/Gemini review for this exact order scope. It does not authorize unrelated scope expansion, production deployment or live order execution. Adapter implementation remains subject to the existing Phase 1.1 task/dependency boundaries. See HIST-20261210-003 and DEC-021. |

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

| APR-011 | 2026-12-10 | Complete initial BTC intelligence system | Explicit owner MOBE master order in chat | Authorizes end-to-end implementation and staging verification of the initial BTC-only intelligence system without routine milestone pauses or the unanimous ChatGPT/Claude/Gemini review gate within this exact scope. Includes backend, data ingestion, persistence, analysis/signals, risk veto, API, frontend integration, operational health and tests. Retains no-live-order-execution, no production trading, no fabricated data, no new provider/paid service, no unrelated asset classes/scope, portability and all material data/risk integrity safeguards. Hyperliquid BTC-USDC authoritative; Binance BTCUSDC fallback-only; no BTCUSDT substitution or silent blending. See HIST-20261210-004. |
