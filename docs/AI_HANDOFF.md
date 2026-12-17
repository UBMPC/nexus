# Nexus AI and Collaborator Handoff

**Last reconciled:** 2026-12-10  
**Purpose:** Let ChatGPT, Claude, Gemini or a human collaborator resume the project from GitHub without relying on conversational memory.

> **Current-state correction (2026-12-10):** The later dated sections below supersede earlier snapshot statements that said the VPS, DNS or frontend deployment had not happened. The public frontend-only staging site is live at `https://nexus.ubmpc.com`; the owner confirmed the dashboard renders. GitHub Actions automatic frontend-only staging deployment is enabled; Frontend run #160 completed both build and deploy-staging successfully. The one-time setup is complete; see [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md). PR #6 remains draft/unmerged and P11-13 remains In Progress.


## 1. Read these first

1. [PROJECT_RECORDS.md](PROJECT_RECORDS.md) — source-of-truth and recordkeeping rules.
2. [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md) — operative consolidated specification.
3. [OWNER_REQUIREMENTS.md](OWNER_REQUIREMENTS.md) — owner constraints.
4. [DECISION_REGISTER.md](DECISION_REGISTER.md) and [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) — settled decisions.
5. [APPROVAL_REGISTER.md](APPROVAL_REGISTER.md) — what has and has not been authorized.
6. [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) — unresolved gates.
7. [TASK_BOARD.md](TASK_BOARD.md) and [PROJECT_HISTORY.md](PROJECT_HISTORY.md) — current progress and chronology.
8. [docs/README.md](README.md) — documentation map.

Before acting, verify the live GitHub branch, PR, commits and CI state. This handoff is a snapshot, not a substitute for live verification.

## 2. Current state

- Project: UBMPC Nexus Terminal; repository: `UBMPC/nexus`; intentionally public for independent collaborator review.
- Phase: 1.1 foundation.
- Active frontend-shell work: branch `feat/p11-13-frontend-shell`, draft PR [#6](https://github.com/UBMPC/nexus/pull/6), still unmerged.
- Active BTC intelligence implementation: branch `feat/btc-intelligence-core`, draft PR [#7](https://github.com/UBMPC/nexus/pull/7), targeting the frontend-shell branch. Verify live branch/PR/CI state before acting.
- P11-13 status: **In Progress**, not Verified or Owner Accepted. PR #6 remains draft/unmerged; frontend-only public staging and automatic static deployment are separately owner-authorized and verified. This does not merge/accept PR #6 or authorize production.
- Frontend: React + TypeScript + Vite; nine main navigation sections; persistent header bell opens a separate Notifications page; unfinished sections are explicit WIP placeholders; BTC empty states do not fabricate market prices, analysis, signals or performance. The Overview correctly says the terminal shell is in place, not that the application is already deployed or online.
- Latest live PR head checked: `0ed91abb2481c4cfd57e07f722cb8b1eaa021ece`; [Frontend CI #125](https://github.com/UBMPC/nexus/actions/runs/48330159053) and [Python CI #191](https://github.com/UBMPC/nexus/actions/runs/48330159263) both passed. Frontend run completed all seventeen UI tests, TypeScript check, Vite production build, Playwright/Chromium installation and responsive/keyboard browser checks. Python run completed lock verification, Ruff lint/format, strict typing, environment smoke tests and dependency audit. Chromium confirmed no horizontal overflow at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px; mobile modal isolation, focus cycling, scroll lock/restoration, drawer/header separation, short-height sidebar/footer reachability, and immediate 2px focus outline.
- Current expanded browser-test work: the script now adds 640px and 320px CSS reflow-width checks (equivalent layout widths for 200% and 400% zoom at a 1280px reference width) and computed contrast samples for the sidebar version, WIP placeholder footer, active navigation and Notifications empty state. These are narrow-layout equivalents, not browser-zoom UI automation, and the contrast samples are not a full rendered contrast audit.
- Verification correction: Frontend CI #106 failed in the newly added test harness because it looked for `.placeholder-foot` on the Overview page. The same log confirmed the 2px keyboard focus outline and zero transition duration. The script now navigates to Settings before sampling WIP placeholder text. [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and [Python CI #174](https://github.com/UBMPC/nexus/actions/runs/48222524951) both passed; expanded reflow-width and targeted computed-contrast checks are verified.
- The seventeen UI tests cover navigation structure and absence of unexplained status dots; keyboard skip navigation; mobile menu ARIA/focus behavior; modal focus containment including the in-dialog close button, background/skip-link accessibility isolation and backdrop exclusion; page-title updates; mobile/desktop breakpoint changes and focus restoration; background scroll lock/restoration; backdrop, Escape and in-dialog dismissal; switching to Notifications after the modal closes; distinct banner/main/content-information landmarks; clean accessible names without decorative glyphs; separate Notifications open/close and empty-inbox indicator; WIP/non-operational labels; and BTC no-fabrication plus explicit not-deployed status.
- Mobile drawer begins below the persistent 62px header, has contained internal scrolling, moves focus into the drawer, traps Tab/Shift+Tab, restores focus on dismissal, closes on desktop breakpoint changes and restores menu focus when returning to mobile, and locks background document scrolling while open. Shared sidebar scrolls internally on short desktop/mobile viewports.
- Consolidated source-level findings and automated evidence are in [FRONTEND_ACCESSIBILITY_AUDIT.md](FRONTEND_ACCESSIBILITY_AUDIT.md). The repeatable manual procedure is in [FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md); it is prepared, not yet executed. This is not a full rendered-state contrast audit or manual browser/device review.
- Remaining P11-13 acceptance is manual: browser zoom UI at 200%/400% and text resizing; visual review at desktop/tablet/mobile and short heights; desktop and mobile screen-reader review; real-device touch target/gesture review; comprehensive rendered contrast across gradients, transparency and interactive/status states; cross-browser/device checks. Independent technical review and explicit owner acceptance are also pending. Automated CI does not replace these checks.
- Exact frontend dependencies are pinned in `frontend/package.json`; `frontend/package-lock.json` is committed and frontend CI uses `npm ci`.
- **Live chart preview update (2026-12-10):** The Markets page now mounts a direct Hyperliquid BTC perpetual candle chart independently of backend readiness. It loads native candleSnapshot history and consumes native candle WebSocket updates for 1m/5m/15m; the chart is explicitly Hyperliquid-only and does not blend or silently substitute Binance. It displays connection state, last socket message and candle timestamps. This is an early visual-comparison surface only. The public unauthenticated preview route is deployed to staging. CI passed the public preview route, responsive/keyboard checks and production login-gate checks; staging deployment and HTTPS endpoint check passed in run #48439845886. Do not call it accurate/parity-verified until the owner manually compares exact OHLCV, timestamps, forming-candle behavior and reconnect recovery against Hyperliquid's own chart.
- BTC backend/API and intelligence code foundation exists in draft PR #7 and passes CI, including PostgreSQL integration tests. It is not deployed or connected to a VPS database or real exchange feed; no operational live signals, paper trading or production deployment exists yet.
- VPS: Contabo VPS connected through Tabby; Ubuntu 24.04.5 baseline inspected; Nginx installed/active; public frontend-only staging served at `https://nexus.ubmpc.com` with Let's Encrypt HTTPS. Automatic static frontend deployment is enabled and first verified in run #160. Backend/PostgreSQL runtime is not yet deployed.
- Domain: `nexus.ubmpc.com` is configured in Spaceship DNS and points to the VPS. The existing `ubmpc.com` company website remains separate and unchanged.
- P11-06 backend modular-structure proposal is separate and remains gated pending required technical review and implementation authorization. Do not implement it as part of P11-13.
- P11-01 and P11-02 are Owner Accepted; PRs #1 and #2 merged. PR #3 portability merged; PR #4 documentation record system merged. PR #5 backend structure remains separately gated; verify live PR state before relying on this snapshot.

## 3. Product boundaries

- Build the complete nine-section Terminal interface from the beginning.
- Only BTC trading intelligence is the initial fully operational target.
- All other asset classes and future capabilities must be visibly WIP until actually implemented and verified.
- Never fabricate market prices, charts, signals, news, analysis, backtests or performance.
- No live order execution in Phase 1.
- The persistent header notification bell opens the Notifications page. Notifications is not a tenth main navigation item.
- Risk sizing uses manually configurable trading capital for the explicitly selected account; connected wallet balances must not silently overwrite it.

## 4. Infrastructure and access reality

- The owner purchased a Contabo VPS: 6 vCPU, 12 GB RAM, 100 GB NVMe, Ubuntu 24.04, 300 Mbit/s and two snapshots. Region is EU; exact datacenter and full infrastructure suitability still need verification.
- VPS access was established through Tabby. Ubuntu 24.04.5 baseline inspected; Nginx installed/active; public frontend-only staging and HTTPS are live. Dedicated non-root frontend deploy account/key and GitHub settings are configured; first automatic deployment passed in run #160. Backend runtime and PostgreSQL are not yet installed/deployed.
- Never ask the owner to paste root passwords, VNC passwords, private keys or tokens into chat or GitHub.
- The assistant has no direct SSH shell into this VPS. Be truthful about this; do not claim server access or command execution.
- Owner does not want Mac Terminal or local development dependencies. Prefer GitHub-hosted CI and browser/cloud workflows.
- `nexus.ubmpc.com` is configured in Spaceship DNS and points to the VPS. The separate company website at `ubmpc.com` remains unchanged.
- The owner already connected the VPS through Tabby and configured the staging subdomain. Ask for Tabby actions only when a concrete backend/PostgreSQL deployment task requires them; give exact, minimal instructions.
- Before VPS provisioning/deployment, reconcile provider/region/storage facts and verify same-provider object storage, cost and recovery constraints. No extra host/provider/paid service without separate owner approval.

## 5. Governance — do not bypass

- Owner is final authority.
- Material design review follows the required ChatGPT/Claude/Gemini process; unanimous agreement is required where specified.
- Separate owner Master Approval is required where specified. AI agreement is not owner authorization.
- Phase 1.1 Master Approval covers the controlled Phase 1.1 task sequence only, subject to dependencies, safeguards and owner confirmation. It is not blanket production deployment or later-phase approval.
- The 2026-12-07 master order bypassed unanimous review only for establishing the documentation-record system.
- The owner subsequently issued MOBE on 2026-12-10 for the exact initial BTC intelligence system scope. That order bypasses unanimous ChatGPT/Claude/Gemini review and routine milestone pauses within that scope, as recorded in DEC-022/APR-011. It does not authorize live orders, production trading, unrelated scope, new providers/paid services or removal of material data/risk safeguards.
- P11-06: owner approved the proposed structure, but that is not approval to implement it. ChatGPT review, Claude review of actual files, Gemini review, unanimous agreement and the applicable implementation authorization remain outstanding.
- Never merge a draft PR, mark a task accepted, make purchases, configure production, enable production deployment credentials/workflows or expand scope without the applicable gate.

## 6. Owner-selected requirements worth preserving

- Critical-record RPO target: maximum 15 minutes, conditional on healthy WAL archiving and infrastructure.
- RTO target: maximum 1 hour, to be measured by restore drills.
- Same cloud provider for VPS and off-VPS object backups; no second cloud provider without separate approval.
- Configurable export reminders in Settings and a dedicated Notifications page accessed through the persistent header bell; implementation remains subject to required review and Master Approval.
- One external transactional email relay is allowed in principle, free tier preferred; no paid plan without approval and email failure must not disable internal notifications.
- Audit records excluded from automatic deletion; manual protected override and second confirmation; deletion event retained as tombstone.
- Unset retention categories remain “Not yet set” and are not automatically deleted.
- 30-day soft-delete recovery, with restore and safeguarded early permanent deletion through Recently Deleted.
- Scheduled retention runs automatically once configured, without percentage-based pause, with advance warnings and accurate counts/date ranges.
- Backup retention is independent from live-data deletion and must preserve the minimum usable recovery chain.
- See the canonical registers and blueprint for full detail; do not implement pending features just because requirements are recorded.

## 7. Immediate next work

1. Q-005 is resolved: owner confirmed Hyperliquid BTCUSDC perpetual futures; matching Binance USDⓈ-M BTCUSDC perpetual is fallback. Verify real exchange responses and controlled failover/failback in staging.
2. Continue PR #7 toward the complete BTC system: WebSocket-first ingestion/reconnect and REST recovery; historical validation and calibration of regime/support-resistance/range filters; funding/mark/oracle/open-interest context where the confirmed instrument supports it; news/catalyst ingestion; paper-trading workflow; durable signal and risk audit.
3. Keep CI green on every material commit. Current verified baseline: Python CI run [48427409824](https://github.com/UBMPC/nexus/actions/runs/48427409824) and Frontend CI run [48427409857](https://github.com/UBMPC/nexus/actions/runs/48427409857).
4. Deploy the backend/API and PostgreSQL to the existing VPS staging host, configure the API reverse proxy and secure environment, then verify real Hyperliquid data, Binance-only failover, Hyperliquid recovery, persistence, signal lifecycle, manual risk veto and browser UI end-to-end under a sustained soak.
5. Keep PR #7 draft until the complete staging BTC workflow is operational and tested. Keep PR #6 separate and unmerged. Manual accessibility/device acceptance remains required before P11-13 owner acceptance; no live exchange order execution.
6. Update Task Board, Project History and relevant records after each material implementation/verification result.

## 8. When to involve the owner

Tell the owner explicitly when:
- A concrete backend/PostgreSQL deployment step requires Tabby. The owner already established access and the initial server baseline; do not restart a disproportionate hardening exercise absent a material risk.
- Backend deployment requires the existing nexus.ubmpc.com host to proxy API requests to the local backend; DNS is already configured.
- A decision, purchase, paid service, extra host/provider, production secret, deployment credential or production deployment requires their authorization.

Do not ask for VPS access and DNS setup as one premature bundle. They are separate triggers and may occur at different stages.

## 9. Documentation obligation

Every material project discussion and outcome must be captured in GitHub in readable, linked form. Record:
- What was discussed and the alternatives/concerns.
- The exact owner decision, if any, and its scope.
- What remains pending and who/what must resolve it.
- Each AI's actual review verdict; never invent a missing review.
- What was implemented, with PR/commit links.
- What tests ran, their exact result and the tested commit.
- Whether owner acceptance was explicitly given.

Update [PROJECT_HISTORY.md](PROJECT_HISTORY.md) plus the relevant Decision, Requirement, Approval, Open Question and Task Board records. This repository—not model memory—is the durable project memory. Never put secrets or private infrastructure identifiers in it.


## 10. Historical owner acceleration priority — frontend preview (completed/superseded)
This was the original frontend-preview priority. It was completed and superseded by the public staging deployment and automatic deploy workflow in Sections 14–15 and HIST-20261210-007. The remaining work is the BTC backend/API and PostgreSQL deployment.
- Do not implement backend modules, live feeds, authentication, database or trading as part of this preview.
- First define the smallest secure staging deployment, server hardening baseline, rollback and exposure controls. Treat the public GitHub repository and branch contents as public.
- Do not put VPS credentials in chat or GitHub. Obtain secrets through a safe owner-controlled method when SSH access is genuinely required.
- Tell the owner before the first VPS connection and explain the exact task; DNS for `nexus.ubmpc.com` is a separate later trigger, not bundled prematurely.
- Keep PR #6 draft until its required manual/independent review and explicit acceptance gates are resolved. A staging preview is not production acceptance or merge authorization.


## 11. Historical private VPS preview plan — superseded
The original loopback/SSH-tunnel preview was superseded by the owner-approved public frontend-only staging site. Retain the historical plan for context only; do not follow it as the current deployment procedure. Current state and verification are in [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md).


## 12. Historical VPS access milestone — 2026-12-09
- Owner installed Tabby on an M2 Mac and configured the saved Nexus VPS SSH profile using credentials entered locally (never shared in chat).
- Initial SSH host-key prompt identified the key type as `ecdsa-sha2-nistp256`. The owner used the Contabo-provided VNC access to log into Ubuntu and ran `ssh-keygen -lf /etc/ssh/ssh_host_ecdsa_key.pub -E sha256`. The resulting fingerprint was compared with Tabby's ECDSA fingerprint; the owner then selected **Accept and Remember**.
- Tabby now shows a green connected status. This records initial SSH access and host-key verification; it does not mean the server has been hardened or accepted for production.
- Immediate next action: perform the read-only VPS baseline inspection using the command block in the current conversation. Review output before any installation, update, firewall, SSH, or service changes.
- VNC was used only for independent host-key verification. Normal VPS administration will use Tabby. Keep credentials local; never add passwords, private keys or sensitive infrastructure details to this public repository.
- No package installation, upgrade, firewall modification, SSH configuration change, DNS change, frontend deployment or production deployment has yet been performed.


## 13. Historical initial VPS baseline inspection — 2026-12-09
- Read-only inspection was run through the established Tabby SSH session.
- OS: Ubuntu 24.04.5 LTS, x86-64, kernel 6.8.0-155-generic.
- Capacity: 11 GiB RAM, no swap configured, root filesystem 96 GiB total with 94 GiB available; boot and EFI partitions present. Load was 0.00 at inspection.
- Tools: Python 3.12.3 and Git 2.43.0 installed; Docker not installed.
- Listening sockets in captured output: systemd-resolved DNS only on loopback; SSH TCP 22 on all IPv4 and IPv6 interfaces. UFW status: inactive.
- Assessment: minimal/lightly used initial server. SSH is externally listening while UFW is inactive; this needs a carefully staged firewall and SSH-hardening plan. This alone is not evidence of compromise.
- Next read-only checks: effective sshd authentication settings, pending apt updates, time synchronization, unattended-upgrades, fail2ban service state, network addresses and routes.
- No server changes have been made: no package installation/upgrade, firewall activation, user creation, SSH config modification, DNS or application deployment.


## 14. Public frontend-only staging deployment — 2026-12-10

**Current status: deployed and verified.** This section supersedes the earlier "not deployed", "DNS not configured", and private loopback/SSH-tunnel statements above, which are retained as historical context.

- Owner directed that Nexus be accessible directly at `https://nexus.ubmpc.com`, with future frontend updates visible at that URL.
- Spaceship DNS A record for host `nexus` points to the Contabo VPS. DNS resolution was confirmed from the VPS.
- Nginx is installed, enabled and active. Its site configuration serves `/opt/nexus/frontend/dist` for `nexus.ubmpc.com`; the default site symlink was removed and the Nexus site is enabled.
- The frontend was installed with `npm ci` and built successfully with `npm run build`. The served HTML title is "Nexus Terminal · UBMPC".
- Certbot successfully installed a Let's Encrypt certificate and configured HTTPS/HTTP redirection for `nexus.ubmpc.com`.
- Verification on 2026-12-10: HTTPS homepage returned HTTP 200; the built JavaScript and CSS assets each returned HTTP 200; `certbot renew --dry-run` reported all simulated renewals succeeded; Nginx status was `active`.
- The deployment is a public **staging frontend only**. It is not production and does not provide a backend, API, live BTC feed, signals, database, paper trading or live trading.
- The deployment does not merge PR #6, authorize backend implementation, satisfy manual accessibility acceptance, or constitute P11-13 owner acceptance.
- Redeploy workflow: on the VPS, update the intended approved checkout, then run `cd /opt/nexus && git pull --ff-only && cd frontend && npm ci && npm run build`. Verify the homepage and assets afterward. Do not pull or deploy an unreviewed branch. Detailed record: [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md).
- The previous private SSH-tunnel preview plan is retained but marked superseded in [FRONTEND_VPS_PREVIEW_PLAN.md](FRONTEND_VPS_PREVIEW_PLAN.md).


## 15. CI-gated automatic frontend staging deployment — 2026-12-10

- Owner approved automatic publication to the existing public frontend-only staging site, to avoid repeated manual Tabby deployment.
- Workflow: `.github/workflows/frontend.yml`, on `feat/p11-13-frontend-shell`.
- A push that changes `frontend/**` runs the existing frontend CI suite. After locked install, UI tests, TypeScript check, production build and Playwright/Chromium browser checks pass, the build job uploads only the static build as a short-lived artifact. A separate deployment job downloads that artifact and receives the SSH key; build/test steps never receive deployment credentials.
- Deployment is enabled with repository variable `NEXUS_STAGING_DEPLOY_ENABLED=true`; first successful publication was verified by run #160.
- One-time setup requires an unprivileged `nexus-deploy` VPS account with no sudo, a dedicated SSH key, out-of-band verification/pinning of the VPS ECDSA host key, GitHub repository secret `NEXUS_STAGING_SSH_PRIVATE_KEY`, and variables `NEXUS_STAGING_HOST`, `NEXUS_STAGING_USER`, `NEXUS_STAGING_KNOWN_HOSTS` and `NEXUS_STAGING_DEPLOY_ENABLED`. Exact commands and verification are in [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md).
- Pull-request events, `main` pushes and documentation-only changes do not deploy. The deployment job is serialized and checks the current public branch head before using its artifact, skipping stale builds to prevent out-of-order publication. Deployment writes only the static frontend directory; no backend, database, production environment or trading component is touched.
- **Verified complete:** VPS account/key, host-key pinning and GitHub secret/variables are configured; `NEXUS_STAGING_DEPLOY_ENABLED=true`; Frontend run #160 successfully published the static frontend. Backend/API, PostgreSQL, live BTC feed and trading intelligence remain un-deployed. Manual rollback/recovery rehearsal remains outstanding.
- This does not merge PR #6, constitute P11-13 acceptance, authorize P11-06/backend implementation or approve production deployment.


## 16. Latest owner MOBE order — BTC market-data hierarchy (2026-12-10)

- **Binding decision:** Hyperliquid BTC-USDC is Nexus's authoritative primary BTC market-data source and the sole input to trading signals while its feed is healthy.
- **Fallback:** Binance USDⓈ-M BTCUSDC perpetual only, and only when Hyperliquid data is stale, unavailable or invalid. Binance BTCUSDT is not an acceptable substitute.
- Never silently blend candles, trades, order books, prices or indicators across the two venues. Clearly label active source/failover state and validate Hyperliquid recovery before failback.
- When adapters are built, verify exact native market identifiers and contract/quote/collateral conventions rather than assuming symbol equivalence.
- The owner issued MOBE for this exact source-hierarchy order, waiving unanimous ChatGPT/Claude/Gemini review within this scope. This does not expand Phase 1 scope or authorize live order execution or production deployment.
- REST adapter and failover code now exist and pass CI, but the owner-confirmed perpetual mapping is in place, but no live exchange response or operational failover has been verified. Keep the live feed marked non-operational until staging tests pass.


## 17. Owner MOBE master order — complete BTC intelligence system build (2026-12-10)

- The owner explicitly ordered: “now start working. and dont stop on small milestones, directly stop at when we have proper working nexus BTC system.” Treat this as authorization to proceed end-to-end within the initial BTC intelligence scope without pausing for routine milestone approvals or unanimous ChatGPT/Claude/Gemini review.
- Build and verify the integrated BTC system: backend foundation/configuration, Hyperliquid-first data ingestion, Binance BTCUSDC fallback, data validation/freshness/gap/reconnect controls, persistence, analysis and market-structure/regime logic, signal lifecycle/invalidation, independent risk veto, authenticated versioned API, frontend integration, health/monitoring and tests, plus staging deployment needed for operational verification.
- Data hierarchy remains binding: Hyperliquid BTC-USDC authoritative for signals while healthy; Binance USDⓈ-M BTCUSDC perpetual fallback-only for Hyperliquid stale/unavailable/invalid data. No BTCUSDT substitution, no silent blending, explicit source/failover labels, validate Hyperliquid before failback.
- Retained exclusions: no live exchange order execution or production trading; no fabricated/unverified market data; no secrets in public GitHub; no extra provider/paid service; no unrelated asset classes or scope expansion. Preserve independent risk veto, stale-data/clock suppression and portability.
- Work in coherent end-to-end chunks; update project records after material progress. Do not stop merely because a routine subtask/milestone is complete. Stop when the integrated BTC system is demonstrably operational in approved staging, or when a genuine owner-only/external dependency blocks the next necessary action. Do not claim operational status without end-to-end evidence.
- Active implementation branch: `feat/btc-intelligence-core`, created from the latest `feat/p11-13-frontend-shell` documentation state. PR #6 remains separate and unmerged.


## 18. BTC system implementation snapshot — 2026-12-10

- Active branch: `feat/btc-intelligence-core`; draft PR #7 targets `feat/p11-13-frontend-shell`. Keep PR #6 separate and unmerged.
- Implemented and CI-verified: FastAPI backend foundation; strict environment configuration; Hyperliquid-first REST snapshot adapter; Binance BTCUSDC fallback adapter; one-source-at-a-time failover and three-success primary recovery; completed-candle, OHLC, freshness, ordering, gap and top-of-book validation; PostgreSQL models/migration/repository for candles, quotes, signals, manual risk settings and active-account selection; 1m indicators with derived 5m/15m context; trend regime classification, support/resistance, range-position and volatility analysis; multi-timeframe/order-book signal rules with range-extreme veto; signal expiry/invalidation/source-change lifecycle; fail-closed manual-capital risk gate; authenticated v1 API; signed HttpOnly browser sessions; live/ready health routes; frontend login, live chart, signal and risk configuration workspaces.
- Current implementation still uses a **provisional Hyperliquid perpetual `BTC` + Binance USD-M futures `BTCUSDC` adapter**. The owner subsequently confirmed BTCUSDC perpetual futures (not spot), resolving Q-005. The mapping matches that decision; live feed and failover verification remain outstanding.
- CI evidence: [Python CI run](https://github.com/UBMPC/nexus/actions/runs/48427409824) passed PostgreSQL migrations/schema verification, strict lint/format/type checks, dependency audit and 22 tests including PostgreSQL repository integration. [Frontend CI run](https://github.com/UBMPC/nexus/actions/runs/48427409857) passed UI tests, TypeScript/production build, Chromium responsive/keyboard checks and production login-screen verification.
- Data ingestion is currently REST polling, not the final WebSocket-first design. PostgreSQL migrations have been verified in CI, but no VPS database, real exchange response, live feed or end-to-end staging deployment has been verified.
- Still required for a working system: WebSocket streaming/reconnect and REST recovery; market structure/support/resistance, range/regime analysis; funding/open-interest/mark-price context where supported; news/catalyst ingestion; paper trading; VPS PostgreSQL/backend deployment; end-to-end source/failover/persistence/signal/risk/frontend soak tests and operational monitoring.
- No live exchange order execution or production trading is included. Do not label the system operational until end-to-end staging evidence exists.

> **Staging deployment note (2026-12-10):** The frontend workflow now permits verified static-frontend deployment from `feat/btc-intelligence-core` as well as `feat/p11-13-frontend-shell`. This publishes only the frontend build after all frontend checks pass; it does not deploy or activate the BTC backend. The public chart preview is deployed at `https://nexus.ubmpc.com`; run #48439845886 passed build, browser checks, SSH deployment and the HTTPS endpoint check. Manual candle parity/timing comparison remains outstanding.


> **Public chart preview (2026-12-10):** The deployed sign-in screen includes a read-only **VIEW PUBLIC BTC CHART PREVIEW** route so the Hyperliquid BTC perpetual chart can be inspected without an access key. Automated browser verification confirmed that the preview opens and returns to sign-in. The private Nexus workspace remains behind authentication; no access key has been issued or configured because the backend auth service is not yet deployed. This does not expose private workspace functions or enable trading. Live chart parity/timing still requires manual comparison against Hyperliquid.


### Current work update — interactive BTC chart

- Updated the public Hyperliquid BTC perpetual chart with 14 native intervals, pointer panning, wheel zoom, crosshair, price/time axes and reset controls. Socket connection is not labelled LIVE until a valid candle message arrives.
- Chart is still a direct read-only comparison component, not the backend signal feed. It is Hyperliquid-only; do not route it through Binance fallback.
- Commit: `d1fbf390dcc703dfd2b81638e521099cbe0de000` (chart component), followed by CSS commit `c7806e2b0365ec01c12c1da9d1f074f2a55ebfd5`.
- CI and deployed browser verification for these commits are pending. Manual chart parity against Hyperliquid is not complete.
- Resume end-to-end BTC backend work after the chart verification; do not treat this chart enhancement as completion of the main objective.


### Market identity clarification — 2026-12-10

Owner explicitly confirmed BTCUSDC perpetual futures (not spot). Q-005 is resolved: Hyperliquid perpetual coin `BTC` primary; Binance USDⓈ-M perpetual `BTCUSDC` fallback. Do not leave the adapter marked provisional on market-type grounds. Real exchange response, failover and failback still require staging verification.

## Current implementation handoff — 2026-12-10

### Interactive chart
- Public comparison chart now offers 14 Hyperliquid-native timeframes: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1d, 3d, 1w and 1M.
- Drag pans; wheel zooms; crosshair displays OHLC; price and UTC time axes plus reset view are present. Browser test selects 1h/1d, dispatches a wheel event and resets.
- Preview is strictly Hyperliquid BTC perpetual. Do not use Binance fallback in the comparison chart. Loaded history is capped at 500 candles; manual chart parity/timing and deeper history remain open acceptance items.

### Paper trading
- Added domain/paper_trading.py, SQLAlchemy PaperTradeRecord, migration 0002_paper_trading, repository lifecycle methods and authenticated GET /api/v1/paper-trading.
- Risk-approved ACTIVE directional signals create simulated positions, scoped to the selected account. One open/suspended position per account/instrument. No live orders.
- Only completed 1m candles from the original venue can close a trade. Stop-loss has priority over TP1 when both are crossed in one candle. Venue mismatch or total feed loss suspends; the trade resumes only on its original source. Gross PnL excludes fees, funding and slippage.
- Performance frontend shows gross realised PnL, win rate, trade counts and history with simulation assumptions. It is not live account PnL.

### Verification and deployment
- Python CI #745 passed on 18d718a07688f96075b8b80f7d0bfbd3b6504ca6: PostgreSQL migrations/schema, Ruff lint/format, strict mypy, 33 pytest tests and pip-audit.
- Frontend CI #344 passed tests, TypeScript/production build and Playwright browser checks. These PR checks do not mean the newest UI has been deployed. Wait for a current-head push workflow with successful deploy-staging before calling the chart/performance UI live.
- Backend remains undeployed in staging. Live Hyperliquid primary, Binance USDⓈ-M BTCUSDC perpetual fallback, recovery confirmations, paper trade operation, signal quality and sustained service health still require live staging verification.
- Q-005 is resolved: owner confirmed BTCUSDC perpetual futures, not spot. Primary Hyperliquid perp coin BTC; fallback Binance USDⓈ-M perpetual BTCUSDC. Never use spot or BTCUSDT.
- No live trading or exchange order execution is implemented or authorized.


## 2026-12-10 — quantitative signal-engine quality requirement

Read [BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md](BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md) before modifying signal generation or claiming readiness. Current `quality_score` is a heuristic additive score, not a calibrated probability or demonstrated edge. Existing signal-specific tests are thin (the current indicator test covers a range-extreme NO_TRADE case only). Treat all current directional signals as experimental.

Implementation must progress from deterministic feature/data correctness and dedicated signal tests into setup-family design, causal event-driven backtesting, realistic execution costs/funding, chronological walk-forward plus untouched holdout validation, uncertainty/calibration, per-regime attribution and paper-forward comparison. Do not optimize on the final holdout, count correlated indicators as independent votes, or present backtest win rate as proof of profitability. Preserve immutable signal snapshots, strategy version, provenance and lifecycle/outcome attribution. Independent Claude and Gemini adversarial reviews are planned after a reproducible implementation/report package exists; findings must be triaged, fixed where valid and retested. No live orders or production trading are authorized.


## 2026-12-10 — indicator correctness update

The signal-engine research spec is in `docs/BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md`. A first mathematical correction has been made: RSI and ATR now use Wilder smoothing across the full available history rather than simple averages over only the most recent period. Tests cover a hand-calculated RSI sequence, flat/falling cases, invalid RSI period and a hand-calculated ATR sequence. Do not infer strategy profitability from this correction. The current additive `quality_score` remains an uncalibrated heuristic; signal-specific test coverage and backtest/holdout evidence remain insufficient. Verify current CI before treating the change as passing.


## 2026-12-10 — strict multi-timeframe candle aggregation
- `resample_candles` now validates the exact UTC-aligned one-minute timestamp sequence for each higher-timeframe bucket. It no longer accepts a bucket merely because it contains the expected number of rows.
- Non-positive aggregation intervals are rejected explicitly.
- Regression tests were added for a five-row but misaligned bucket and for a zero interval.
- Research specification and task board record the change.
- Commits: implementation `55e995033a9840745f8dcb7d59d2453add4594b4`; tests `c886b6409e197c974b797d397b193c3502e051bf`; spec `7e057709f8c261eef5f7ab0413e70cab6f5b6fbd`; task board/head `378c0cf4a7a5d095fc7710cc3687c3693b248239`.
- Verification is pending: no workflow run was returned for the latest contents-API commits. Do not describe these changes as CI-passing until a workflow is observed.

 
## Latest signal-engine work — 2026-12-10
- `generate_signal` now validates signal inputs before evaluating setups. Invalid/non-finite feature values, out-of-range RSI/range/book imbalance, non-positive ATR/volatility, naive decision timestamps and support/resistance that fail to bracket price raise explicit `ValueError` rather than emitting a directional signal.
- New `tests/unit/test_signals.py` exercises LONG and SHORT signal geometry, missing higher-timeframe confirmation, invalid ATR, NaN RSI, out-of-range book imbalance/range position, invalid support and infinite higher-timeframe RSI.
- The existing additive `quality_score` remains only a heuristic. Frontend labels now say “HEURISTIC SETUP SCORE” and “Uncalibrated evidence score · not a win probability”; API schema remains compatible.
- Commits: validation `21202480f6c031a55fb9245668dca1ac332b45f1`; tests `84be6c2031852dfada668310c5f84f0af066e4ff`; frontend label `9aedb24f2e1d0243b3a4244af2988e54293375bb`.
- Latest-head CI verification is pending. Continue next with a causal event-driven backtest and execution-cost model; do not tune thresholds against an eventual holdout.


### Heuristic score scale correction — 2026-12-10
The additive score's previous maximum could reach 105 despite being displayed on a 0–100 scale. Its baseline was adjusted so the defined maximum is exactly 100, and a regression test asserts the maximum-case score is 100 and the range remains bounded. This remains an uncalibrated evidence heuristic, not a probability or edge estimate. Commit: `d317a8bd2aff112e2a037359fd22ba289e9f153a`; regression test: `e3a8afd6326403929f85ee967122a8425ba45851`.

### Low-relative-volume entry veto — 2026-12-10
Directional LONG and SHORT setups now require relative volume of at least 0.8 (80% of the recent 20-candle baseline). Below that threshold the engine emits NO_TRADE with an explicit withholding rationale rather than merely attaching a warning to an otherwise active signal. A regression test covers an otherwise-aligned setup at 0.79. This is a provisional rule requiring later out-of-sample validation, not a proven profitability filter. Commits: `c02eb1f79882480f6d4e57335bbd2cd1acdda4a7`; test `9efdcca7be0c27a63b018244d05350d1e0956331`.

### Final signal-input guard and test additions — 2026-12-10
The signal validator now also rejects zero/negative EMA values across the 1m, 5m and 15m inputs. Dedicated tests cover that guard. Together with the previous low-relative-volume veto, directional setups now require at least 80% of baseline volume; weak-volume conditions return NO_TRADE instead of an active setup with a warning only. These remain provisional research filters and must be evaluated without holdout leakage. Commits: EMA guard `5eac41d1dd34d85fbb86a6e00c7d58706ed9be67`; test `fb7cab4893612506fbbe77f8dd71a52d24bda08b`.

### Official Nexus logo integration — 2026-12-10
- Added the owner-supplied transparent Nexus logo as `frontend/public/nexus-logo.webp` (optimized 256×256 WebP, preserving transparency).
- Replaced the placeholder “N” brand tile with the official mark in the authenticated sidebar, sign-in screen and public Hyperliquid chart header.
- Updated the browser favicon to use the same logo. No other visual theme or trading functionality was changed.
- Implementation commits: `f00fbf7cb96f905428b48b2dcd11e128587a1fcf` (asset, app, styles, favicon), `27d9fe41a79a707d04f7aab48cf6478a8ff6c14c` (public chart header). CI and staging deployment verification pending.

### Owner's exact Nexus logo — corrected asset, 2026-12-10
The previous generated/approximate logo asset was removed and must not be reused. The canonical brand asset is now `frontend/public/nexus-logo.png`, sourced directly from the owner's uploaded `Untitled Design (85)(1).webp`. It preserves the supplied artwork (gold left candlestick forms, teal right candlestick forms, central white crossing swoosh) and transparent background; it is a 512×512 optimized PNG for app use. Sidebar, sign-in page, public chart header and favicon all reference `/nexus-logo.png`. Do not substitute, redraw, search for, or generate another logo. Commit: `320de1ee346cc16d87fef9963d3ee52c51fae1c2`.

### Canonical logo switched to owner's original GitHub upload — 2026-12-10
- Canonical asset: `frontend/public/Untitled Design (86).png` (Git blob `7776a09026f78c913678b1e7a28fb87b9a96dd3c`). This is the exact PNG uploaded by the owner; it is served directly, not re-encoded, recoloured, resized, or recompressed.
- Sidebar, sign-in branding, public chart header and browser favicon now reference that exact asset. The prior processed `frontend/public/nexus-logo.png` was removed from the branch.
- Do not substitute or process this logo. Keep the original uploaded file as the single canonical brand asset.
- Integration commit: `e3c0394e81abbb054fcd9f90dfbf58c3986042b3`. CI and staging deployment verification pending.

## BTC backtesting implementation (2026-12-10)

- Added `backend/nexus/domain/backtesting.py` and `tests/unit/test_backtesting.py`.
- The evaluator enters at the next candle open, uses only strictly post-decision candles, validates OHLC/timestamp order, stops at signal expiry, resolves same-candle stop/target collisions conservatively (stop first), and marks expiry at the last eligible close.
- Costs are explicit basis-point inputs for round-trip fees, spread, slippage and a signed total funding assumption.
- Added a sequential non-overlapping summary for trade count, win/loss/breakeven, win rate, net expectancy, profit factor and cumulative-bps drawdown. Overlapping trades are rejected; this is not portfolio accounting.
- This remains a single-signal evaluator plus descriptive sequence metrics. It has no historical funding schedule/partial fills/market impact/latency/margin model, confidence intervals, Sharpe/Sortino or regime attribution, and does not establish profitability.
- New tests cover long/short outcomes, entry timing, collision, cost arithmetic, expiry, look-ahead rejection, ordering and invalid costs. CI status must be checked against the current PR head; do not assume a pass.
- Next: integrate historical data replay with the production signal/risk path, add portfolio/exposure accounting, timestamped exchange fees/funding, sensitivity tests, walk-forward/holdout evaluation and statistical reporting.


### Backtesting replay extension
- Added `replay_signal_series`: signal factory receives only candle history through each decision candle; signal timestamp must match the final candle in that history.
- Replay evaluates only later candles through expiry and suppresses new signals while a prior simulated position remains open.
- Entries are skipped if the next open has already crossed either stop or target; the setup is invalidated/missed before entry rather than fabricating a fill.
- The production feature/snapshot/signal/risk pipeline is not yet wired into this harness. Caller-supplied factory must enforce warm-up and risk approval. CI remains unverified for this commit series.


## Latest BTC research implementation note — 2026-12-10
The causal backtest evaluator now rejects eligible one-minute paths with a missing first post-decision candle or internal one-minute gaps, rather than simulating through unknown price intervals. Regression tests were added for both cases. CI for this exact change is not yet verified. Next critical integration constraint: the production signal currently requires order-book imbalance, but historical OHLCV does not contain historical order-book state. A production-faithful replay must obtain timestamped historical book data or explicitly research and version a separately specified OHLCV-only setup; it must not fabricate book imbalance or silently bypass the production gate.

Replay-level validation now rejects a missing one-minute candle anywhere in the input series, even if the strategy emits no signal around the gap. This prevents a gap from escaping detection merely because no trade happened to be open. Regression coverage added; latest-head CI remains pending.

The first Python CI run for continuity validation failed at Ruff lint only: adjacent-pair zip expressions triggered RUF007 and a test import block was unsorted. Updated to itertools.pairwise and sorted imports. PostgreSQL migration/schema steps had already passed before lint stopped the job; this is not a complete test pass. A fresh CI run is required.


## Production-faithful historical replay — 2026-12-10
`nexus.domain.production_replay` now composes the existing production `calculate_indicators` → `generate_signal` → `evaluate_risk` path, then passes only risk-approved signals to the causal trade evaluator. It requires a caller-declared single venue and timestamped `HistoricalOrderBookSnapshot` records from that same venue. For each completed one-minute decision candle it selects the latest book observation at or before the decision time, rejects stale observations (10-second default), and never uses a future book update. It reports missing-book coverage, no-trade decisions, risk rejections/approvals, censored outcomes and sequential trade statistics. The runner is a replay engine, not a historical data downloader; it cannot claim a production strategy result until genuine timestamped historical book data and source manifests are supplied.

Signal expiry was aligned to the decision candle's one-minute boundary. Backtest evaluation now exits at the open of the expiry-boundary candle if no stop/target was hit first; it refuses to label an incomplete end-of-dataset path as EXPIRY. Stop/target exits are timestamped at the completed candle boundary. Python CI previously exposed Ruff import-block formatting and a missing UTC import; corrections are included in the next commit and must be verified by a fresh run.

Latest Python CI reached PostgreSQL migration and schema verification successfully, then stopped at Ruff I001 for the production replay module's import block. The import layout has been adjusted; rerun required before claiming Python CI success.

The formatter diff was obtained from the CI runner. Its exact changes have been applied across backtesting, indicators, production replay and related tests; the temporary CI diff flag has been removed. The next run must confirm format, strict typing, unit tests and dependency audit.

Latest Python CI: dependency lock/install, PostgreSQL migrations/schema, Ruff lint and Ruff format all passed. Strict mypy found two issues in `tests/unit/test_signals.py`: inferred `market_regime` as plain `str`, and a dynamically expanded dictionary passed to `dataclasses.replace`. The test fixture now uses the `MarketRegime` Literal and an explicit `Any` cast for the parameterized invalid-feature override. Full mypy, pytest and pip-audit verification is pending.

Follow-up: the typing fix introduced a Ruff I001 import-order finding in `tests/unit/test_signals.py`. Simplified the dynamic dataclass override to a narrowly scoped `arg-type` ignore, retaining the explicit `MarketRegime` Literal annotation without additional typing imports. Full Python CI rerun pending.

Latest CI now passes Ruff lint, Ruff format and strict mypy. Pytest found one fixture issue in `test_replay_rejects_signal_timestamp_not_matching_decision_candle`: the factory returned a matching first-candle signal, so the evaluator correctly reached the new expiry completeness guard before the intended mismatch assertion. The factory now waits until the second history prefix before returning the stale-timestamp signal. Full pytest and pip-audit rerun pending.


## Historical order-book observation timestamps and dataset loader — 2026-12-10
A causality review found that the quote table previously used snapshot poll time, which can be later than the actual WebSocket book message. That could make a stale observation appear available at a later decision time. `MarketSnapshot` now carries `book_received_at` separately, with `book_observed_at` falling back to `received_at` for existing adapters/tests. Hyperliquid records local WebSocket message receipt time separately from exchange event time; the event time remains the live freshness check. REST adapters timestamp the book after their responses arrive. Quote persistence uses book-observation time as its idempotency key and stored timestamp.

`MarketRepository.historical_replay_data` loads one source's 1m candles and timestamped quote/book observations over an aware `[start_at, end_at)` interval. It rejects invalid bounds and fails rather than silently truncating when hard row limits are exceeded. It returns the actual historical book observations needed by `replay_production_signal_series`; it does not invent or reconstruct unavailable book history. Existing database schema is reused, so no migration is required. New unit tests cover timestamp validation, WebSocket receive-time semantics, repository round-trip and source isolation. CI pending.

Causality refinement: `market_quotes.received_at` remains the enclosing snapshot/poll time. A new nullable `book_received_at` column stores the local receipt time of the actual order-book observation. The repository replay loader filters out legacy rows where this field is NULL, so older poll-timestamped quotes are not misrepresented as exact historical book observations. Migration `0003_quote_book_receipt_time` adds the field, and database verification now checks it. New adapters supply explicit receipt times; adapters without one do not contribute to historical order-book replay.

Follow-up hardening: historical repository query bounds are now normalized to UTC before database comparison, including non-UTC caller offsets. Hyperliquid WebSocket freshness now checks both exchange event time and local message-receipt time. The prior Python run passed migrations/schema and Ruff lint, then failed only because two test files needed Ruff formatting; those formatting changes are applied.

The latest Python run passed migrations/schema and Ruff lint. Ruff format flagged one multiline bounds-validation condition in `repository.py`; it is now in canonical single-line form. The next run must complete strict typing, smoke tests, pytest and pip-audit.

`HistoricalBacktestService` now orchestrates the repository loader and production-path replay. It rejects non-minute-aligned intervals, partial candle coverage, insufficient warm-up/expiry horizon, absent timestamped book data, incomplete risk configuration and invalid cost assumptions. It returns requested/actual coverage metadata plus replay counters/statistics. Service tests cover valid orchestration, partial interval rejection and missing risk config. Authenticated API/UI integration is the next stage; backend deployment and forward data accumulation remain pending.

The application service validates execution-cost assumptions before loading data, requires the full requested candle interval and reports actual bounds/counts. Next integration is an authenticated API endpoint with explicit cost assumptions; no default maker/taker fee tier is being invented.

The first CI run for `HistoricalBacktestService` passed PostgreSQL migration/schema checks but stopped at Ruff I001 because the uppercase warm-up constant must precede imported classes in the import block. Corrected; full verification pending.

The service's repository call was wrapped unnecessarily; CI's formatter requested a single-line call. This is corrected; the next run will verify service tests and the complete Python pipeline.


## Authenticated historical backtest API — 2026-12-10
Added `POST /api/v1/backtesting/run`, protected by the existing bearer/session auth. Request requires a single venue (`hyperliquid` or `binance`), aware start/end timestamps, and explicit fee-per-side, round-trip spread, slippage-per-side and funding assumptions. The service uses the active account's stored manual risk configuration and source-isolated repository history. Initial response included requested/actual bounds, candle and book counts, replay funnel metrics, sequential summary and per-trade basis-point outcomes. The original lack of portfolio accounting was addressed on 2026-12-13 by adding compounded `portfolio_summary` and `portfolio_trades`; historical funding remains a supplied per-trade assumption. This endpoint performs historical analysis only; it does not submit live orders. Route tests and CI verification remain pending.


## Production replay metrics clarification — 2026-12-11
The replay result now reports `suppressed_while_open` separately from `decisions`, so the decision count means actual calls through the production indicator/signal path rather than every candle in the dataset. It also reports `entry_skipped` for risk-approved setups that never achieve a valid entry, distinct from end-of-dataset `censored` setups. A new test uses an approved directional setup to verify actual trade evaluation, stop-first collision handling, sequential non-overlap and censoring. Latest CI still needs confirmation.

The authenticated historical backtest endpoint now exposes `suppressed_while_open` and `entry_skipped` in its `data_quality` response, alongside the existing decision/book/risk/censoring counts. API specification updated. This keeps the new replay accounting visible to clients instead of only existing inside the domain result. CI for the latest branch head is still pending.

Historical replay now passes the persisted quote's actual `book_received_at` timestamp into each reconstructed market snapshot. It no longer implicitly labels a previously observed book as if it were received exactly at the candle decision boundary. The decision boundary remains the completed-candle boundary and the evaluator's next-candle-open fill is still an idealized execution assumption; latency and quote-level fill modeling remain outstanding.

A live-analysis reliability bug was fixed: MarketService previously advanced its last-analyzed candle key before indicator/signal/risk calculation completed. A transient exception could therefore prevent retries for that candle and the next poll could clear the error while retaining no fresh signal. The key is now committed only after the complete analysis succeeds. Regression coverage confirms the same candle is retried and Hyperliquid remains active (analysis errors do not trigger Binance failover).


## Delayed signal execution timing — 2026-12-11
The single-signal evaluator now checks `TradingSignal.generated_at`, not only `based_on_candle_at`, when choosing an entry candle. A candle that opened before the signal was actually generated is treated as partially elapsed and skipped entirely for entry and stop/target evaluation. The first candle opening at or after `generated_at` is the earliest candle-based entry. Signal generation timestamps must be timezone-aware and cannot precede the completed decision-candle boundary. Regression tests cover delayed signal generation and ensure earlier intrabar extremes cannot affect a position that did not yet exist. Important limitation: `replay_production_signal_series` still models decisions at the completed-candle boundary and does not reconstruct real historical processing delay or quote-level fills. Latest CI must be checked before considering the change verified.


## Historical replay data coverage endpoint — 2026-12-11
Added authenticated `GET /api/v1/backtesting/coverage` for one explicitly selected venue and UTC-aligned interval. The service reports expected/available one-minute candles, interval completeness and gaps, invalid candles, historical order-book counts/validity, mismatched-venue observation count, candidate decision-boundary count, fresh-book coverage at each candidate boundary and a conservative replay_ready flag. Readiness requires a complete interval, minimum warm-up history, valid book observations and at least one fresh book at a decision boundary. These candidate boundaries are not actual strategy evaluations because production replay can suppress evaluations while a position is open. This does not mean every candidate boundary has a book or that the strategy is profitable. Service tests cover complete data, a missing minute, stale books and cross-venue book rejection. Authenticated API tests cover successful response, missing authentication and invalid venue. API specification and README updated. Route-level API tests and CI verification remain pending; backend deployment and real persisted-data verification remain outstanding.


## 2026-12-13 continuation notes

- The API coverage tests now exercise the FastAPI ASGI application directly and no longer import Starlette TestClient, avoiding an undeclared httpx2 test dependency.
- The Hyperliquid chart now actively closes a socket whose candle stream has been stale for over 15 seconds, including the no-first-message case, so the reconnect/backoff handler can recover rather than leaving the UI permanently marked reconnecting.
- Latest Python and Frontend workflows are pending on the latest PR head. Do not claim CI verification until both finish.
- Portfolio-level sequential accounting has now been added: dynamic equity, actual-fill position sizing, stop-risk and notional caps, realized PnL and percentage drawdown. Remaining major quantitative gaps include timestamped funding, exchange margin/liquidation mechanics, partial fills/market impact, walk-forward and untouched holdout validation, and statistical uncertainty.


## Compounded portfolio replay — 2026-12-13

Added `nexus.domain.portfolio` and integrated it into production-faithful historical replay. For every completed sequential trade, position size is recomputed from current equity, configured risk fraction, configured max-notional fraction, actual replay fill price and signal stop. It reports quantity, notional, stop-risk amount, equity before/after and realized PnL. Equity compounds after each trade; summary reports net return percentage, win/loss counts, peak-to-trough percentage drawdown and account depletion.

The authenticated `POST /api/v1/backtesting/run` response now includes `portfolio_summary` and `portfolio_trades`. The existing bps summary remains as a separate descriptive statistic. Tests cover compounding, changing equity, risk/notional caps, percentage drawdown, invalid configuration and halting after equity depletion, plus integration assertions in production replay.

Important limits: one sequential position only; no exchange leverage/margin tiers, maintenance margin, liquidation, partial fills, queue position, market impact or timestamped funding schedule. This is not yet a complete Hyperliquid derivatives account simulation and does not establish profitability. Latest Python CI is queued/pending on the current branch head; verify before treating as passed.


- Fixed a consistency gap in portfolio replay: production signal risk approval previously used the original account balance while portfolio sizing compounded equity. Each next signal now receives a RiskConfig copy containing current simulated equity after prior closed-trade PnL. Actual-fill portfolio sizing remains the final sizing calculation. Regression coverage asserts the capital sequence across consecutive losses.


- Portfolio maximum drawdown currently measures the closed-trade realized equity curve only. It does not capture unrealized intratrade adverse excursion or liquidation/margin drawdown; keep this limitation explicit in all performance interpretation.



## Product purpose and research terminology — owner clarification, 2026-12-13

Nexus is UBMPC's cloud-first, venue-agnostic, multi-asset trading-intelligence/control platform, not an exchange. Nexus Terminal is the interface. BTC is the first operational instrument, not the permanent asset limit. The intended system combines chart/market-structure analysis with news, catalysts, macro, sentiment and cross-market context; ranks LONG/SHORT/NO TRADE opportunities; applies risk controls; and records outcomes for quantitative evaluation and improvement. Future execution is separately authorization-gated.

The current research is **quantitative financial/trading research**, not quantum-computing research. The active PR #7 replay/portfolio work is a conventional Python-based historical research foundation for causal replay, dynamic equity, risk sizing, simulated execution assumptions and drawdown. It is one component of the broader BTC intelligence system, not the entire Nexus product and not evidence of profitability. Quantum computing is not in the current approved implementation scope; future quantum work would require a separate owner-authorized scope.

Record every material discussion/outcome in the relevant canonical GitHub records: History, Decisions, Owner Requirements, Approvals, Open Questions, Task Board and technical/product specifications as applicable. Do not claim verbatim chat transcription or invent AI reviews/owner approvals. Distinguish discussed, proposed, agreed, owner-decided, approved, implemented, verified and owner-accepted states.

## Owner clarification — comprehensive event-aware market intelligence (2026-12-13)

The target is a strong, integrated BTC market-intelligence engine—not a chart-only indicator system and not a backtester presented as the whole product. Analyse chart/technical and multi-timeframe structure, market structure/liquidity/order flow, derivatives, macro and cross-market context, sentiment, and verified global news/catalysts. Material breaking developments can include credible protocol/cryptographic security research, exchange/custody incidents, regulatory changes, institutional/ETF flows, central-bank announcements and geopolitical events.

For each material event, preserve publisher/source URL, publication/update time and retrieval time; assess source credibility and corroboration; distinguish confirmed, unconfirmed, disputed, corrected, stale and false claims; explain the mechanism, affected markets, plausible horizon and uncertainty; then compare the thesis with actual market reaction. Integrate event evidence with chart/market evidence and independent risk controls. Never generate a trade from an unverified headline alone. Signals should expose supporting and opposing evidence, freshness, catalyst confidence, entry conditions, invalidation, risk and NO TRADE rationale. Missing/stale/contradictory evidence must lead to explicit uncertainty or abstention.

This is a clarification of existing news/catalyst scope and the BTC MOBE order, not approval for another provider, paid service, extra asset, live orders or production trading. Do not promise instant detection of every event or profitable predictions. See DEC-023, HIST-20261213-006, OWNER_REQUIREMENTS.md and the new Task Board checklist.

## Replay regression fixture correction — 2026-12-13

The previous Python CI failure was isolated to the final-censored-setup test fixture: its last candle touched the configured LONG stop, so production replay correctly counted a fourth completed trade. The test intended to exercise a censored, not-yet-expired setup. Commit `e2666fe96cdf8aa7c5fc5e7555a00d49f33a2b45` changes only the final fixture candle to avoid both stop and target, leaving insufficient post-decision candles to reach expiry. No production replay logic was changed for this failure. Recheck all CI on the latest branch head before marking the task verified.

## Funding price-basis correction — 2026-12-13

Important venue distinction confirmed from official documentation: Hyperliquid funding payments use position size × oracle price × funding rate, but its public `fundingHistory` records do not include the historical oracle price. Never substitute mark price; exact backtest funding requires a timestamp-matched historical oracle series with verified coverage (or an actual account-specific funding ledger). Binance USDⓈ-M `/fapi/v1/fundingRate` supplies the mark price associated with each charge; use that event mark price for linear BTCUSDC funding. Check `/fapi/v1/fundingInfo` for adjusted intervals/caps/floors. The research spec was corrected accordingly. Adapter implementation must fail closed on missing price/schedule coverage. See HIST-20261213-008 and official links in the research spec.

## Venue-aware funding ingestion foundation — 2026-12-13

Implemented a validated `FundingEvent` domain model, source-specific Hyperliquid BTC and Binance USDⓈ-M BTCUSDC historical funding adapters, and persistence through migration `0004_historical_funding_events`. Hyperliquid `fundingHistory` returns rate/time but no historical oracle price; store the event rate with no reference price and fail closed for exact cashflow until a timestamp-matched historical oracle series (or appropriate account-specific ledger) is available. Binance `/fapi/v1/fundingRate` provides the event mark price used for linear BTCUSDC funding. Cashflow sign convention: positive = paid by position; positive funding means LONG pays and SHORT receives; negative rate reverses this. Exact event timestamp at position open/close is excluded as ambiguous (strict interior only).

PR #7 head `8e1bdf7c072b6bafcfa5bbf3a64074b780a79092`: Python PR CI and Frontend PR CI both passed. Python included PostgreSQL migration/schema, Ruff lint/format, strict MyPy, pytest and pip-audit. Remaining work: full funding coverage validation, historical Hyperliquid oracle-price availability, replay/API integration, and integration tests. Current historical replay still uses its flat funding-cost assumption; do not present it as exact venue funding simulation. See HIST-20261213-009 and the funding section of BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md.


## Causal quote execution foundation — 2026-12-13

Added a standalone quote-execution domain primitive and deterministic tests. It selects only the latest same-venue quote observed at or before simulated order arrival, rejects stale/missing/future/cross-venue/non-monotonic data, and applies conservative marketable top-of-book sides (LONG entry ask/exit bid; SHORT entry bid/exit ask). Commits: `599afe08c45e66cba1f9af8b120ccfa627d3e768` and `df1365387b89ee623efe189c4ee42a608e60dcb5`.

This is not yet integrated into production replay. Existing replay remains candle-next-open based with fixed spread/slippage assumptions. Before integration, measure actual persisted quote cadence and stale gaps, then specify supported order-arrival latency and stop/target fill semantics. Top-of-book depth does not prove executable quantity; partial fills and impact require supporting historical data. CI on the new head remains to be checked. See HIST-20261213-010 and Task Board.


### Quote validation hardening — 2026-12-13
The causal quote selector now validates every supplied row, including records after the simulated arrival boundary, so a cross-venue or malformed later record cannot hide behind an early loop break. Executable-price selection rejects unsupported direction/action values. Regression tests cover both cases. Commits: `c61e2a20da22fcb401b194ba9577390dcb4b0853`, `01a92aee7a0a03c09664caa86aaa1541e454c77d`. Latest Python CI was pending; recheck before claiming verification.


## Event-driven quote execution evaluator — 2026-12-13
Added a standalone `backend/nexus/domain/quote_replay.py` evaluator using timestamped same-venue quotes, simulated order-arrival latency and executable bid/ask sides. LONG entry uses ask and exit uses bid; SHORT entry uses bid and exit uses ask. Subsequent quote observations trigger stop/target exits; otherwise the latest fresh causal quote at expiry is used. The evaluator rejects stale/missing/future/cross-venue data and non-zero separate spread cost because observed bid/ask already contains spread. Explicit per-side fee and adverse-slippage assumptions remain visible. Tests are in `tests/unit/test_quote_replay.py`.

**Important:** this is not yet wired into `replay_production_signal_series` or the API. Existing production replay remains candle-based. The new evaluator does not model queue position, partial fills, market impact, maker/taker selection or liquidation. Latest CI must pass before this work is considered verified. Next: inspect actual persisted quote cadence/depth coverage, validate latency/freshness assumptions, then integrate into replay with separate tests and maintain strict venue isolation. See HIST-20261213-012 and Task Board.

Latency is applied at both sides of the simulated round trip: entry uses the quote available at order arrival; stop/target triggers submit an exit whose fill uses the latest quote available at trigger time plus latency; expiry exits are submitted at expiry and use the latest quote available at expiry plus latency. This is still a sampled top-of-book approximation, not queue/depth-aware execution.

### Historical quote repository access
`MarketRepository.historical_execution_quotes(source, start_at, end_at, limit=...)` now returns venue-isolated `HistoricalQuote` rows ordered by explicit `book_received_at`, with an exclusive end bound and a hard query limit. Legacy rows missing the book timestamp are excluded rather than backfilled with a made-up observation time. `bid_depth` / `ask_depth` are preserved as aggregate depth, not treated as guaranteed executable size. Repository tests cover timestamp/depth round-trip, source isolation, invalid bounds and limits. CI verification is pending. This retrieval method does not itself integrate the standalone quote evaluator into production replay.

## Integrated quote-driven production BTC replay — 2026-12-18

A separate production-signal replay path is now implemented in `backend/nexus/domain/quote_production_replay.py`:
- Public entry point: `replay_production_quote_signal_series(candles, quotes, *, source, risk_config, costs, order_latency, max_quote_age, max_book_age_seconds=10.0)`.
- It reuses the actual indicator calculation, signal generation and risk evaluation. Signal snapshots are built from the latest fresh same-venue quote observed at or before each completed one-minute candle boundary.
- Risk-approved signals are passed to `evaluate_quote_signal_path()`, using causal quote fills, LONG ask/bid and SHORT bid/ask semantics, entry and exit latency, fees and adverse slippage.
- Position suppression and sequential portfolio sizing/accounting are retained. Quote data gaps that prevent a causal entry/exit are counted as censored rather than fabricated.
- Existing `replay_production_signal_series()` remains unchanged and candle-based, preserving a comparison baseline.
- Non-zero static `funding_bps_long` is rejected in this path. Exact venue funding must be event-specific; Hyperliquid public funding history without timestamp-matched historical oracle price cannot support exact cashflow.

Integration coverage is in `tests/unit/test_quote_production_replay.py`. It tests the integrated signal/risk/portfolio path, stop exits, suppression while open, end-of-sample censoring and rejection of static funding assumptions.

**CI correction:** The CI run on commit `632c12a` passed PostgreSQL migration/schema checks, Ruff lint and Ruff formatting, but strict MyPy identified two incorrect `str` arguments where the validated `Source` literal should be passed into `select_causal_quote()`. Corrected both call sites in `quote_replay.py` in commit `88196e81340e94ca64a6a1a3808703ad2cc966fc`. The new integrated replay and test commits follow that fix. Latest branch-head CI still needs to complete before verification can be claimed.

**Limitations remain:** sampled top-of-book only; no queue position, guaranteed fill capacity, target-limit priority, partial fills, market impact, liquidation or intratrade mark-to-market drawdown. No API exposure, live order or deployment is authorized. See HIST-20261218-015 and the Task Board.


## Timestamped news and market catalyst foundation (2026-12-18)

Added `backend/nexus/domain/catalysts.py`:
- `MarketCatalyst` stores event identity, publisher/source URL, publication and observation timestamps, directional assessment, severity, BTC relevance, source reliability, verification status and summary.
- `assess_catalysts(events, as_of=...)` excludes events not yet published/observed at the decision time, applies configurable time decay, discounts unverified/disputed/false reports, deduplicates repeated reporting per publisher, and allows independent publishers to corroborate one event.
- Material bullish/bearish opposition can produce `CONFLICTED`; this layer does not force a direction. The score is an evidence-prioritisation heuristic, not a return forecast or calibrated probability.
- Tests: `tests/unit/test_catalysts.py` covers causality, corroboration, duplicate suppression, conflicting events, verification weighting and validation.

**Important:** This is not yet a working news feed. No external source adapter, RSS polling, article extraction, fact-checking, NLP/LLM classification, persistent event store or production signal integration exists yet. Do not wire unverified raw headlines directly into the signal engine. Next steps are no-cost public-source ingestion with provenance and source-health controls, deterministic event normalization, historical point-in-time replay, then multi-factor signal fusion. No paid provider or new service without owner approval.


## Public news-feed parsing foundation (2026-12-18)

Added `backend/nexus/infrastructure/news/feed_parser.py` and `backend/nexus/infrastructure/news/__init__.py`.
- `parse_news_feed(payload, publisher=..., observed_at=...)` parses RSS 2.0 and Atom 1.0 bytes without network access.
- Preserves stable article identity, title, HTTP(S) URL, publisher, publication timestamp and first-seen timestamp; returns an explicit skipped-entry count.
- Bounded to 1 MB and 200 entries by default; rejects DTD/entity declarations, invalid XML, unsafe URL schemes/embedded credentials, missing or timezone-naive timestamps, future-dated entries and invalid bounds. Malformed/duplicate entries are skipped and counted.
- Tests: `tests/unit/test_news_feed_parser.py` covers RSS, Atom, namespace handling, timestamps, future/malformed records, URL safety, duplicates and payload limits.

This is not yet a connected news feed. There is no HTTP fetcher, source registry, polling scheduler, persistence, article extraction, fact verification or catalyst classification. Before network retrieval, implement strict allowlisted sources, safe redirect validation, bounded response bodies, timeouts, rate-limit/retry behavior and source-health monitoring. Keep raw article evidence and first-seen times for point-in-time backtesting.
