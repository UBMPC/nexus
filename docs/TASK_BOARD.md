# Phase 1.1 Task Board

Status vocabulary: **Not Started**, **In Progress**, **Blocked**, **Ready for Verification**, **Verified**, **Owner Accepted**. Do not mark work complete without evidence and owner confirmation.

| ID | Task | Current status | Acceptance evidence |
|---|---|---|---|
| P11-01 | Repository and documentation foundation | Owner Accepted | V1.1 authority/scope wording; V1.0 truncation provenance; DMC and configured-capital consistency; measurable exit criteria; unanimous reviews; merged PR #1 and commit `95f7bc0d3f98ce0091d2ad850751f97380d04ae1` |
| P11-02 | Cloud Python development environment | Owner Accepted | Python 3.13 pin; reproducible `pyproject.toml` and committed `uv.lock`; pinned cloud CI; dependency audit; no local-device runtime/test dependency; CI runs #32 and #35 passed; owner accepted and PR #2 merged to main at `f90ffb3954c4c78bc78beedda43a34de832ac679` |
| P11-03 | Select/provision initial VPS and frontend staging | Complete — frontend-only staging verified | Contabo VPS connected through Tabby; Ubuntu 24.04.5 baseline recorded; Nginx active; `nexus.ubmpc.com` DNS and Let's Encrypt HTTPS configured; owner confirmed dashboard renders. Homepage and JS/CSS assets returned HTTP 200; Certbot dry-run renewal succeeded. Dedicated non-root SSH deploy account, pinned host key and GitHub repository settings are configured. [Frontend run #160](https://github.com/UBMPC/nexus/actions/runs/48417575656) passed full CI/browser checks and the separate staging deployment job. Static frontend only; backend/API and BTC system remain separate. See `docs/VPS_STAGING_DEPLOYMENT.md`. |
| P11-04 | Secure server access | In Progress — staging deploy access verified | Tabby SSH and independent ECDSA host-key verification completed. Dedicated non-root `nexus-deploy` account/key, authorized_keys and pinned GitHub Actions host key verified; first automated deploy passed. Root/password SSH settings have not been changed. Do not expand into a disproportionate hardening exercise absent a material risk; preserve a recovery-safe access path. |
| P11-05 | Server operating baseline | In Progress — initial baseline recorded | Ubuntu 24.04.5, x86-64, kernel, RAM/disk, Python/Git, listeners, SSH exposure and UFW inactive state inspected; Nginx/HTTPS staging verified. Pending only the baseline items required for backend operation: updates, time synchronization, PostgreSQL storage/backup and service health. No blanket security-hardening detour. |
| P11-06 | Modular project structure | Not Started | Proposed structure remains subject to required unanimous technical review and implementation authorization; no unnecessary empty/future modules |
| P11-07 | Configuration management | Not Started | Validated config, safe defaults, secret separation |
| P11-08 | Multi-asset instrument management | Not Started | Structured IDs; BTC operational boundary; other instruments clearly non-operational |
| P11-09 | PostgreSQL and migrations | In Progress — schema/migrations CI-verified | SQLAlchemy models and Alembic initial migration cover candles, quotes, signals, manual risk settings and system settings. PostgreSQL 16 migration, schema verification and repository round-trip/idempotency passed in Python CI run #48427409824. VPS PostgreSQL deployment, roles, backup/WAL chain, DMC safeguards and restore rehearsal remain outstanding; resolve key-custodian/offline-copy question before backup implementation. |
| P11-10 | Logging and error handling | Not Started | Structured logs, redaction, correlation and tested failure paths |
| P11-11 | Application controller | Not Started | Lifecycle, configuration, dependency and health orchestration |
| BTC-BT-02 | Causal single-signal evaluator and chronological replay harness | Implemented — CI pending | Next-candle-open entry, strict post-decision timestamps, OHLC validation, expiry-window evaluation, conservative stop-first collision handling, expiry mark-to-close, explicit fee/spread/slippage/funding assumptions, sequential non-overlapping expectancy/profit-factor/win-rate/drawdown summaries, prefix-only causal replay, one-position lockout, pre-entry stop/target gap invalidation, and long/short/cost/expiry/look-ahead/statistics tests. This is a single-trade evaluator plus descriptive sequence metrics, not portfolio simulation or evidence of an edge. See `docs/BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md`. |
| BTC-CHART-01 | Direct Hyperliquid BTC perpetual chart preview | Deployed — manual market-data comparison pending | Markets page includes the direct chart; sign-in now offers a public read-only preview route. CI and Playwright verify the preview route, responsive/keyboard behavior and retained authentication gate. Staging deployment run #48439845886 passed. No Binance data is mixed into the chart. Owner still needs to compare OHLCV, candle timestamps/forming-candle timing and reconnect behavior against Hyperliquid UI. This is not the validated backend signal feed. |
| P11-12 | Initial API endpoints | In Progress — code and CI verified | FastAPI v1 market/status/snapshot/candle/signal/risk routes, signed HttpOnly browser session auth, health endpoints and risk configuration API implemented. Python CI and PostgreSQL integration pass. VPS API deployment, reverse proxy, real-feed validation and end-to-end browser/API verification remain. |
| P11-13 | Complete frontend shell | In Progress | React/TypeScript/Vite shell with nine-section navigation, separate header-bell Notifications page, explicit WIP boundaries and BTC no-fabrication states. Seventeen Vitest + React Testing Library tests cover navigation, accessible names/landmarks, skip link, page titles, modal drawer focus containment/restoration, background and skip-link isolation, backdrop exclusion, breakpoint changes, scroll lock, dismissal paths, Notifications, WIP labels and BTC empty states. Focus-visible styling now gives an immediate 2px outline with transitions disabled. [Frontend CI #100](https://github.com/UBMPC/nexus/actions/runs/48221038663) and [Python CI #166](https://github.com/UBMPC/nexus/actions/runs/48221038619) passed; Chromium confirmed no horizontal overflow at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px, modal isolation, focus cycling, scroll lock/restoration, short-height sidebar/footer reachability and visible focus. Expanded Playwright checks add 640px/320px reflow-width tests (200%/400%-equivalent widths) and computed contrast samples for sidebar/version, WIP placeholder footer, active navigation and Notifications empty state. Frontend CI #106 failed only because the new test queried `.placeholder-foot` while Overview was displayed; logs showed the actual keyboard outline passed. The test now navigates to Settings before sampling WIP text. [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and [Python CI #174](https://github.com/UBMPC/nexus/actions/runs/48222524951) both passed on corrected test commit `c02eafa980296b1c39fc36adf69c93fcfc934643`. The expanded automated checks are now verified. Later real browser zoom UI, rendered contrast across gradients/transparency/all states, screen-reader testing on desktop and mobile, real-device touch testing, independent technical review and explicit owner acceptance remain pending. See [Frontend Accessibility and Responsive Review](FRONTEND_ACCESSIBILITY_AUDIT.md), HIST-20261209-038 through HIST-20261209-040. The live PR #6 head `0ed91abb2481c4cfd57e07f722cb8b1eaa021ece` passed [Frontend CI #125](https://github.com/UBMPC/nexus/actions/runs/48330159053) and [Python CI #191](https://github.com/UBMPC/nexus/actions/runs/48330159263). These latest runs validate the current PR head; they do not replace manual browser/device acceptance. |
| P11-14 | Environment separation | Not Started | Dev/staging/prod isolation and promotion controls; production runtime secrets and data remain outside public GitHub; GitHub production deployment credentials, production environment secrets and any production deployment workflow are prohibited unless separately approved by the owner |
| P11-15 | Deployment/startup procedures | In Progress — frontend deploy automated | Static frontend CI-gated GitHub Actions deployment to existing staging is verified in run #160. Backend/PostgreSQL startup, systemd service, Nginx API reverse proxy, secure environment file, migration/rollback and recovery runbook still need implementation and staging verification. |
| P11-16 | Automated tests | In Progress — initial suites passing | Python CI run #48427409824 passed 22 tests including PostgreSQL integration, Ruff, strict mypy and dependency audit. Frontend CI run #48427409857 passed UI tests, TypeScript, production build and Chromium responsive/keyboard/auth checks. Extend coverage for WebSocket recovery, real exchange adapters, signal lifecycle and sustained staging behavior. |
| P11-17 | Run and verify tests | In Progress — CI verified; staging E2E pending | Current Python/Frontend CI runs and tested commit evidence are recorded. Real VPS database, exchange connectivity, failover, persistence, risk veto and full frontend-to-API staging soak tests remain. |

## P11-01 documentation acceptance evidence
- V1.0 archival copy remains unchanged and its truncation is disclosed in V1.1 as Section 16 ending mid-sentence at “The mi”; no missing text is reconstructed.
- V1.1 states that Master Approval covers controlled Phase 1.1 execution only and identifies owner-return gates for purchases, paid services, additional providers and production deployment.
- DMC export formats, deletion granularities and distinct data categories are explicit and consistent across V1.1, Technical Decisions and Data Dictionary.
- Configured trading capital is distinguished from connected wallet actual balance in V1.1, Data Dictionary and API contract.
- Phase 1.1 exit criteria are measurable and use the Testing Guide evidence template.
- Gemini and Claude independently agreed with the correction set.
- Documentation foundation PR #1 was merged to main at commit `95f7bc0d3f98ce0091d2ad850751f97380d04ae1`; owner confirmed proceeding after the merge. This task is Owner Accepted.

## P11-02 acceptance evidence
- A clean GitHub-hosted `ubuntu-24.04` runner installs the Python 3.13 interpreter selected by `.python-version`.
- `pyproject.toml` declares `requires-python = ">=3.13"`; the committed `uv.lock` resolves the complete declared dependency set and records exact versions/hashes.
- CI pins the `uv` version and every third-party action to a full commit SHA.
- CI runs `uv lock --check` and `uv sync --locked --all-groups --no-build`; stale or missing lock state fails, and core dependencies cannot fall back to source builds.
- Ruff lint/format checks, strict mypy checks and pytest smoke tests pass on the hosted runner.
- Dependency audit runs and findings are reviewed; no vulnerability is silently ignored.
- Workflow permissions default to `contents: read`; no `pull_request_target` or repository secrets are used.
- `.gitignore` excludes environment files, local databases, backup files and private key material.
- No Python runtime, dependency installation or test execution is required on the owner's Mac.
- Run #32 passed on implementation commit `04be421dce41443c00bfa2964f7f5cd9d4867fc6` (run ID `47462949655`): Python 3.13.18; `uv lock --check` (58 packages resolved); wheel-only locked sync (56 packages installed); Ruff lint/format; strict mypy; pytest (1 passed); pip-audit (no known vulnerabilities).
- [Run #35](https://github.com/UBMPC/nexus/actions/runs/47463581286) passed on final PR head `be105be1556e0d81542b74ba4f64c42fa4810f99` (run ID `47463581286`), including lock verification, locked dependency installation, Ruff, strict mypy, pytest and pip-audit.
- On 2026-12-05, the owner replied “ok” to the explicit request to accept P11-02 and approve merging PR #2. PR #2 was squash-merged to `main` at [commit `f90ffb3954c4c78bc78beedda43a34de832ac679`](https://github.com/UBMPC/nexus/commit/f90ffb3954c4c78bc78beedda43a34de832ac679). This task is Owner Accepted.

## P11-13 initial implementation record (historical snapshot — 2026-12-08; superseded by the current Task Board row and later dated entries)
- 2026-12-08: Started the independent frontend-shell task on branch `feat/p11-13-frontend-shell`.
- Added the React/TypeScript/Vite application entry point, nine-section navigation, responsive dark terminal layout, separate notification inbox view and explicit WIP pages.
- The BTC overview intentionally displays unavailable states rather than simulated market values or operational claims.
- This is an initial code scaffold only. GitHub Actions type-check and production build passed on earlier PR head `c08b363cbc45428150898c4614fa32f82f058634` (Frontend run #2, run ID `48118203469`) and again on source commit `5fc9b36a2003610435dde396a70a148f9e23cdb8` (Frontend run #8, [run ID `48121460075`](https://github.com/UBMPC/nexus/actions/runs/48121460075)). Frontend run #9 and Python CI run #75 both passed on source commit `3c45ff76410564e393976f444a7e6d3fbc9ee45b`; subsequent commits are documentation-only. Dependency lockfile generation, automated UI tests, technical review and owner acceptance remain outstanding.
- No backend, VPS, deployment, credentials, market-data integration or live-trading capability was changed.

## Portability acceptance evidence
- Core application/domain modules have no provider SDK or provider-specific CLI dependencies.
- Host/provider-specific provisioning and operational settings are isolated in version-controlled deployment definitions.
- On an owner-approved staging host, a second bootstrap run reports zero configuration changes; a clean rebuild reaches health-ready within a measured duration recorded in evidence.
- No provider SDK import or provider-specific CLI invocation exists in `backend/`, verified by static inspection.
- Repository secret scanning has zero confirmed, unremediated secret exposures; infrastructure identifiers such as hostnames, IPs, bucket endpoints, account identifiers and monitoring heartbeat URLs are absent from public templates.
- The availability and enabled state of GitHub secret scanning and push protection are verified and recorded before P11-14 acceptance; if unavailable, an equivalent reviewed scan is recorded.
- PostgreSQL schema is reproducible through Alembic; a verified base-backup plus complete required WAL chain can be restored using documented standard PostgreSQL tooling on compatible infrastructure.
- Client integrations use the authenticated versioned API and do not access PostgreSQL directly.
- Production secrets, data, backup artifacts and encryption keys are absent from the public repository.
- GitHub production deployment credentials, production environment secrets and production deployment workflows are not authorized without separate explicit owner approval.
- A migration/recovery rehearsal is performed only within an owner-approved staging environment. The base-backup/WAL restore and rollback test completes within 60 minutes from restore start to verified health-ready state; with healthy WAL archiving, the latest recoverable critical-record timestamp is no more than 15 minutes behind the simulated failure point. Record integrity checks, rollback readiness, duration and observed data loss. If no suitable staging environment is approved or available, the rehearsal is gated and this acceptance evidence remains incomplete. Any additional host, paid resource or second-provider rehearsal requires separate owner approval.
- No extra provider, paid service, multi-cloud architecture or later-phase client implementation is introduced by this requirement.

## Blocking gates
- No production BTC data accumulation before full DMC safeguards pass staging.
- No dependent deployment until infrastructure, time, backup and security verification gates are documented.
- No paid subscriptions, second cloud provider or purchase without explicit approval.
- No production deployment of unverified changes.


### P11-13 keyboard skip-navigation refinement — 2026-12-08
- Added a visible-on-focus “Skip to main content” link so keyboard users can bypass repeated navigation; the main content target is programmatically focusable.
- Added a regression test for the link destination and focusable target. Frontend CI run #34 (ID `48126821922`) passed on source commit `6c10021d905a2d82a676315e88ab83093bdd50c4`, including all eight UI tests, TypeScript checking and production build. Python CI run #100 (ID `48126822014`) also passed on that source commit.
- P11-13 remains In Progress. Visual/responsive review, broader accessibility review, independent technical review and explicit owner acceptance remain outstanding.


### P11-13 mobile header/sidebar layering refinement — 2026-12-08
- Responsive review found that the open mobile sidebar occupied the same top area as the persistent header, potentially covering the menu control used to close it.
- Adjusted the mobile sidebar to begin below the 62px header; the backdrop already begins at the same boundary. This keeps the persistent header/menu control accessible while the navigation drawer is open.
- Change is committed; CI verification for this latest CSS commit is pending. P11-13 remains In Progress.


### P11-13 desktop short-viewport refinement — 2026-12-08
- **Finding/change:** Source review found the shared desktop sidebar did not have its own overflow handling at short viewport heights, even though mobile navigation did. Added vertical overflow and contained scroll behavior to the base sidebar rule so desktop and mobile can both reach every navigation item and the sidebar footer when the viewport is short.
- **Implementation:** Commit `81d643489ec8bdee22d7a096ab706cac4a3b1d7a` on `feat/p11-13-frontend-shell`.
- **Verification:** This exact commit passed [Frontend CI #45](https://github.com/UBMPC/nexus/actions/runs/48153086323) and [Python CI #111](https://github.com/UBMPC/nexus/actions/runs/48153086391). Frontend CI confirmed all eight UI tests passed, TypeScript checking passed, and the Vite production build completed. Python CI completed successfully. Both workflows tested source commit `81d643489ec8bdee22d7a096ab706cac4a3b1d7a`.
- **Status:** P11-13 remains In Progress; PR #6 remains open/draft. Real-browser visual review, broader accessibility review, technical review and owner acceptance remain pending.


### P11-13 mobile navigation focus management — 2026-12-08
- **Finding/change:** Keyboard and assistive-technology review found that opening the mobile navigation did not move keyboard focus into the drawer, and dismissing it did not consistently return focus to the menu control. The first navigation item now receives focus when the drawer opens; Escape and backdrop dismissal return focus to the menu button. Selecting a section from the drawer also returns focus to the menu control.
- **Implementation:** App commit `7e5ffc2c5de5b46a83e03d4ff76f0cd1c01fe41a`; regression assertions added in `977b963bfd1a39b992726405fb9616edc063eb58`.
- **Verification:** Exact source commit `977b963bfd1a39b992726405fb9616edc063eb58` passed [Frontend CI run #48](https://github.com/UBMPC/nexus/actions/runs/48153586877) and [Python CI run #114](https://github.com/UBMPC/nexus/actions/runs/48153586858). Frontend logs confirm locked npm install, eight passing UI tests, TypeScript check and Vite production build. Python CI completed successfully.
- **Status:** P11-13 remains In Progress. Automated focus regression assertions pass; real-browser/device review and full accessibility review remain outstanding.


### P11-13 mobile navigation focus containment — 2026-12-08
- **Finding/change:** Further keyboard review found that focus was restored on drawer open/close but could still tab out of the open mobile navigation into page controls behind the backdrop. The open drawer now exposes modal-dialog semantics and traps forward/backward Tab navigation between the first and last navigation items. Escape and backdrop dismissal continue to close it and restore focus to the menu control.
- **Implementation:** App change `cc791dba5076c9f42290e56d35af7f8e13feca47`; regression test commit `39eac6991bcf39562a39906d2149dc1944a60775`.
- **Verification:** Exact test/source commit `39eac6991bcf39562a39906d2149dc1944a60775` passed [Frontend CI run](https://github.com/UBMPC/nexus/actions/runs/48158870746) and [Python CI run](https://github.com/UBMPC/nexus/actions/runs/48158870731). Frontend logs confirm nine passing UI tests, TypeScript checking and Vite production build. Python CI completed successfully.
- **Status:** P11-13 remains In Progress. Automated keyboard-focus containment checks pass; real-browser keyboard/screen-reader/device review remains outstanding.


### P11-13 mobile drawer background scroll lock — 2026-12-08
- **Finding/change:** While the mobile navigation drawer was open, the underlying page could still scroll. The drawer effect now saves the body's prior inline overflow value, sets `overflow: hidden` while open, and restores the prior value on cleanup/close.
- **Implementation:** App commit `872a49a019a408bc1dc8b9503ecb6077bff55179`; regression test commit `c736744cd9224fac811968a46cf50e31fc9365e2`.
- **Verification:** Exact source/test commit `c736744cd9224fac811968a46cf50e31fc9365e2` passed [Frontend CI](https://github.com/UBMPC/nexus/actions/runs/48159234836) and [Python CI](https://github.com/UBMPC/nexus/actions/runs/48159234804). Frontend logs confirm ten passing UI tests, TypeScript check and Vite production build; Python CI completed successfully.
- **Status:** P11-13 remains In Progress. Automated scroll-lock and restoration test passes; real-browser mobile Safari/Chrome scroll behavior still requires device review.


### P11-13 empty-inbox notification indicator correction — 2026-12-08
- **Finding/change:** The header bell displayed a static unread indicator even though the Notifications page explicitly reported an empty inbox and no connected notification services. Removed the dot and its unused CSS so the interface does not imply an unread alert that does not exist. Added a regression assertion to the Notifications page test.
- **Implementation:** App commit `0d85da39be808ae927cf0d0e432eea1af62123a9`, test commit `84216c8e3dd04fdf4cfb2a0176525361a15d8442`, CSS cleanup commit `6fde6dee0ce6c869000ad3116dfb651c17b41c4a`.
- **Verification:** Exact latest source commit `6fde6dee0ce6c869000ad3116dfb651c17b41c4a` passed [Frontend CI](https://github.com/UBMPC/nexus/actions/runs/48159555679) and [Python CI](https://github.com/UBMPC/nexus/actions/runs/48159555673). Frontend logs confirm ten passing UI tests, TypeScript check and Vite production build; Python CI completed successfully.
- **Status:** P11-13 remains In Progress. Empty inbox no longer visually claims an unread item. Real-browser/device visual review remains outstanding.


### P11-13 CI failure-notification clarification — 2026-12-09
- Recent GitHub "run failed" notifications correspond to historical Frontend CI runs #104–#107 during iterative development of the Chromium browser-check script. They failed in the browser-check test step due to test-harness selector/page-state assumptions; inspected #107 log confirms the keyboard focus outline assertion passed before a contrast sample failed because the selected quick-card description was absent from the current page.
- The browser-check issue was corrected; expanded browser checks passed in Frontend CI #108 and Python CI #174. The latest documentation commit `4ba0f567311b81c5ad4b47476c68702d9553fff7` passed Frontend CI #121 and Python CI #187.
- These emails do not indicate a production outage or Python/backend failure. GitHub retains and may notify about each historical failed run after later commits turn the branch green. Manual device/accessibility acceptance remains outstanding. See HIST-20261209-041.


### P11-13 latest PR-head verification and manual acceptance preparation — 2026-12-09
- Latest PR head `5fb6f53ec148abe26465d9fb2b04b8cab3df3c57` passed Frontend CI #122 and Python CI #188. Frontend: [#122](https://github.com/UBMPC/nexus/actions/runs/48327355457); Python: [#188](https://github.com/UBMPC/nexus/actions/runs/48327355080).
- Frontend completed all seventeen UI tests, TypeScript check, Vite production build and Chromium responsive/keyboard/reflow/targeted computed-contrast checks. No failed steps in this run.
- Added `docs/FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md` with repeatable owner/reviewer procedures and an evidence template for browser zoom, visual review, keyboard, screen readers, touch devices, rendered contrast and cross-browser checks.
- The guide is preparation only. No manual test, independent review or owner acceptance is claimed complete. P11-13 remains In Progress; PR #6 remains draft/unmerged.


### P11-13 latest branch-head verification — 2026-12-09
- **Tested PR head:** `4762be3f7db2cabc151df260ced185a3e7467f27`.
- **Frontend CI #123:** Passed — locked install, seventeen UI tests, TypeScript, Vite production build, pinned Playwright + Chromium installation, responsive and keyboard browser checks.
- **Python CI #189:** Passed — dependency-lock verification, locked install, Ruff lint/format, strict typing, environment smoke tests and dependency vulnerability audit.
- **Remaining:** Manual acceptance guide not yet executed; independent technical review and explicit owner acceptance remain required. PR #6 remains draft/unmerged.
- **Next preparation:** Define a frontend-only, non-production VPS staging task so the owner can inspect the visual interface. VPS access and DNS are separate steps; do not request DNS before a deployment-ready hostname/HTTPS plan. No backend or P11-06 work is authorized by this staging objective.


### P11-13 frontend-only VPS preview preparation — 2026-12-09
- **Owner direction:** Accelerate toward connecting the Contabo VPS and seeing the Nexus interface in a browser.
- **Plan:** [FRONTEND_VPS_PREVIEW_PLAN.md](FRONTEND_VPS_PREVIEW_PLAN.md) defines a static-only private preview bound to VPS loopback and viewed through an SSH local port-forward. This avoids exposing an unfinished shell publicly and avoids premature DNS.
- **Next owner action:** Establish the first SSH session using an SSH client and the Contabo credentials stored locally; do not send passwords in chat. ChatGPT will guide baseline inspection and hardening.
- **Scope:** No backend, database, live data, authentication, trading, production deployment, public listener or DNS change. PR #6 remains draft; preview does not imply owner acceptance or merge authorization.


### P11-04 / P11-05 — Initial VPS baseline inspection — 2026-12-09
- **Access:** Tabby SSH connected; ECDSA host fingerprint independently verified through Contabo VNC.
- **Observed OS:** Ubuntu 24.04.5 LTS, x86-64, kernel 6.8.0-155-generic.
- **Observed capacity:** 11 GiB RAM; no swap; root filesystem 96 GiB total / 94 GiB available; boot and EFI partitions present; system load 0.00 at inspection.
- **Observed tools:** Python 3.12.3 and Git 2.43.0 present; Docker absent.
- **Network/security observations:** SSH listens on TCP 22 on all IPv4 and IPv6 interfaces; UFW reports inactive. No other non-loopback listener appeared in the captured `ss -tulpn` output.
- **Interpretation:** Fresh/lightly used server baseline; exposed SSH plus inactive host firewall requires deliberate hardening. This is not evidence of compromise.
- **Next:** Read-only inspection of effective SSH authentication policy, pending updates, time synchronization, unattended-upgrades, fail2ban, interface addresses and routing. No firewall, SSH, package or account changes until these results are reviewed and a recovery-safe sequence is prepared.
- **Not done:** No package installation/upgrade, account creation, firewall activation, SSH configuration change, DNS or deployment.


## P11-03 automatic staging deployment preparation — 2026-12-10
- Owner approved automatic publication to the existing public frontend-only staging site, to avoid repeated manual Tabby deployment steps.
- Added a gated, separate deployment job to `.github/workflows/frontend.yml`. It runs only on pushes to `feat/p11-13-frontend-shell`, only after the existing full frontend test/build/Playwright checks pass, and only when `NEXUS_STAGING_DEPLOY_ENABLED=true`. The deploy job is serialized and checks that its commit is still the branch head before publication.
- Deployment uses a dedicated unprivileged `nexus-deploy` SSH account, strict pinned host-key verification and a write-only target directory for static frontend files; no root SSH or sudo is granted to the deployment account. Build/test and deploy are separate jobs: the deployment key is never exposed to npm, UI tests or Playwright, and the deploy job downloads only the built static artifact.
- PR events, `main` pushes and documentation-only changes do not deploy. This does not merge PR #6 or authorize production deployment.
- **Verified state:** one-time VPS account/key setup, host fingerprint verification and GitHub repository secret/variables are complete. Repository variable `NEXUS_STAGING_DEPLOY_ENABLED=true`. Frontend run #160 passed the build and deploy-staging jobs, including successful static publication and HTTPS verification. Manual rollback/recovery rehearsal remains outstanding.


## MOBE BTC intelligence implementation — 2026-12-10

**Authorization:** DEC-022 / APR-011. The owner explicitly ordered end-to-end initial BTC system implementation and instructed not to stop at routine milestones. This exact workstream bypasses unanimous three-AI review; live order execution, production trading, unrelated assets/scope, extra providers/paid services and material data/risk safeguards remain excluded.

**Active branch:** `feat/btc-intelligence-core`, draft PR [#7](https://github.com/UBMPC/nexus/pull/7), based on `feat/p11-13-frontend-shell`. Keep PR #6 separate and unmerged.

**Implemented in code and CI-verified:**
- Hyperliquid-primary REST adapter and Binance BTCUSDC fallback adapter; source-exclusive feed manager with three-success Hyperliquid recovery, venue identity checks and stale-receipt rejection.
- Completed-candle, OHLC, ordering, gap, freshness and top-of-book validation.
- PostgreSQL persistence and Alembic migration for candles, quotes, signals, risk configs and active-account settings; historical candle backfill and idempotent writes.
- 1m EMA/RSI/ATR/volume, derived 5m/15m context, trend regime classification, nearest support/resistance, range position and volatility; signal filters avoid trend-following entries at recent range extremes. Thresholds remain heuristic and require historical validation/calibration.
- Signal status lifecycle: ACTIVE, SUSPENDED, EXPIRED, INVALIDATED and SUPERSEDED; independent fail-closed manual-capital risk veto.
- Authenticated FastAPI v1 routes, signed HttpOnly browser sessions, persisted per-account manual risk settings and active-account selection.
- Frontend production login, source-labelled BTC chart, market status, signal/risk view and Risk Centre configuration; other sections remain WIP.

**Verification baseline (2026-12-10):**
- [Python CI run #48427409824](https://github.com/UBMPC/nexus/actions/runs/48427409824): PostgreSQL 16 migration/schema verification, strict lint/format/type checks, dependency audit and 22 tests including PostgreSQL repository round-trip/idempotency.
- [Frontend CI run #48427409857](https://github.com/UBMPC/nexus/actions/runs/48427409857): frontend tests, TypeScript, production build, test-only browser build, Chromium responsive/keyboard checks and production login-screen verification.
- These are CI results, not live exchange or VPS operational verification.

**Still required before calling the BTC system operational:**
- [x] Owner confirmation: Hyperliquid BTCUSDC perpetual futures (not spot); matching Binance USDⓈ-M BTCUSDC perpetual fallback (Q-005 resolved, HIST-20261210-009). Remaining: verify real exchange responses and controlled failover/failback in staging.
- WebSocket-first streaming, reconnect/backoff, REST recovery and real-feed failover soak.
- Historical validation/calibration of the current regime, support/resistance, range-position and signal-quality heuristics.
- Derivatives context (funding, mark/oracle, open interest) where the confirmed instrument supports it.
- News/catalyst ingestion and paper-trading workflow.
- VPS PostgreSQL/backend deployment, API reverse proxy, service startup/recovery and secure environment configuration.
- End-to-end staging tests: actual Hyperliquid feed, Binance-only fallback during controlled failure, validated Hyperliquid failback, durable persistence, signal lifecycle, manual risk veto, browser login and sustained operation.
- Manual frontend accessibility/device acceptance and P11-13 owner acceptance remain separate.


> **Staging deployment note (2026-12-10):** The frontend workflow now permits verified static-frontend deployment from `feat/btc-intelligence-core` as well as `feat/p11-13-frontend-shell`. This publishes only the frontend build after all frontend checks pass; it does not deploy or activate the BTC backend. The public chart preview is deployed at `https://nexus.ubmpc.com`; run #48439845886 passed build, browser checks, SSH deployment and the HTTPS endpoint check. Manual candle parity/timing comparison remains outstanding.


> **Public chart preview (2026-12-10):** The sign-in screen now includes a read-only **VIEW PUBLIC BTC CHART PREVIEW** route so the Hyperliquid BTC perpetual chart can be inspected without an access key. The private Nexus workspace remains behind authentication; no access key has been issued or configured because the backend auth service is not yet deployed. This does not expose private workspace functions or enable trading. Live chart parity/timing still requires manual comparison against Hyperliquid.


### Interactive chart enhancement — 2026-12-10

- Implemented expanded native Hyperliquid intervals: 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1d, 3d, 1w and 1M.
- Added pointer drag-to-pan, wheel zoom, crosshair with candle OHLC readout, price/time axes, reset view, mobile touch drag and honest WebSocket status (socket-open alone no longer marks the feed live).
- The chart continues to read only Hyperliquid BTC perpetual native candles; no Binance blending or fallback is used in the comparison preview.
- Pending CI/browser verification and manual check against Hyperliquid's chart for each selected interval. Current loaded history is capped at 500 candles; deeper server-side historical pagination remains a follow-up if needed.
- Continue the MOBE-authorized BTC system workstream without pausing at this UI milestone. Remaining core blockers include confirmed instrument mapping in canonical docs, WebSocket-first backend ingestion/recovery, news/catalyst and paper-trading workflow, and staging deployment/soak verification.

## BTC intelligence implementation — 2026-12-10 update

| ID | Task | Current status | Acceptance evidence |
|---|---|---|---|
| BTC-CHART-02 | Interactive Hyperliquid chart | Implemented; PR browser CI passed; staging deployment and owner parity acceptance pending | 14 native intervals (1m–1M), pointer pan, wheel zoom, crosshair/OHLC, price/time axes, reset. Browser check covers interval selection, wheel event and reset. Hyperliquid-only preview; 500-candle loaded-history cap remains. |
| BTC-PAPER-01 | Risk-gated simulated trade lifecycle | Implemented; backend CI verified; live staging acceptance pending | Auto-open only from risk-approved ACTIVE signals; one open/suspended position per account/instrument; completed 1m candle exits; conservative stop-first resolution; source-bound suspension/resumption; no live orders. |
| BTC-PAPER-02 | Persist paper trade history and account-scoped summary | Implemented; migration/integration test passed | Migration 0002_paper_trading; authenticated GET /api/v1/paper-trading; active-account-filtered trade history and gross-PnL/win-rate counts. |
| BTC-PAPER-03 | Performance workspace | Implemented in frontend; frontend CI passed; staging deployment pending | Summary metrics and trade-history table; explicit simulation assumptions and no-live-order disclosure. |
| BTC-CORE-REMAINING | Complete operational BTC intelligence system | In Progress | Remaining: backend staging deployment, live source/failover validation, signal and risk acceptance, live soak, news/catalyst ingestion and final end-to-end operational verification. |

**Paper simulation assumptions:** Gross PnL only; fees, funding and slippage are excluded. A completed candle that touches both stop and TP1 is treated as a stop-loss. Simulated positions are not evaluated on a different venue. When no validated feed is available, open simulations are suspended. No automatic or manual live order endpoint exists.

**Verification:** Python CI #745 passed on 18d718a07688f96075b8b80f7d0bfbd3b6504ca6: PostgreSQL migrations/schema, Ruff, strict mypy, 33 tests and pip-audit. Frontend CI #344 passed tests, production build and browser checks. Both were PR checks; current-head staging deployment remains pending.


## Quantitative signal-engine standard — 2026-12-10

- Added [BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md](BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md) as the required research, mathematical-validation, backtesting and release-acceptance standard for the BTC signal engine.
- Code inspection found the current `quality_score` is an uncalibrated additive heuristic over EMA/RSI/timeframe/volume/order-book/range conditions. It is **not** a probability of success, calibrated confidence or evidence of profitability. Existing signal-specific automated coverage is notably thin: the current indicator suite checks only a range-extreme NO_TRADE signal case.
- New required work: explicit signal-family hypotheses and versioning; causal feature definitions; data-quality gates; correlation-aware evidence; realistic fee/spread/slippage/funding models; event-driven chronological backtesting; walk-forward and untouched holdout validation; calibration/uncertainty reporting; per-regime and per-setup attribution; paper-forward comparison; and independent adversarial review.
- Until these gates pass, signals remain experimental and must not be represented as suitable for real-money decisions. NO TRADE is an acceptable and often correct output. No live order execution is authorized.
- Status: specification committed; implementation and evidence are still outstanding. This is a quality requirement within the existing MOBE-authorized BTC scope, not a claim that the engine is now validated.


### Quantitative indicator correction — 2026-12-10
- Replaced the prior simple rolling-window RSI calculation with Wilder's recursively smoothed RSI, seeded from the first period of price changes and using the full available history.
- Replaced the prior simple rolling ATR average with Wilder's recursively smoothed ATR, likewise using the full available true-range history.
- Added regression tests for Wilder RSI values, flat/falling edge cases, invalid periods and a hand-calculated Wilder ATR example.
- This corrects two standard-indicator calculation choices; it does **not** validate the overall strategy or establish profitability. The additive signal score remains heuristic and the strategy remains experimental.
- Latest relevant code commits: indicator implementation `505717b4ff0507dcdda3597244cb8a2886ef2e52`; RSI tests `f57bf985d3bfc47f08f1ec6156c364e9cf0e63ca`; ATR test `6427b45a5c2fbb505cc30ed90025768e3880f40d`. CI for the newest head is queued/in progress; no pass is claimed yet.


### Higher-timeframe candle integrity — 2026-12-10
- Updated resampling to require the exact expected UTC-aligned one-minute timestamps for each higher-timeframe bucket; matching row count alone is no longer sufficient.
- Added regression tests for misaligned buckets and invalid intervals.
- This protects multi-timeframe indicators and regime classification from malformed aggregation. It does not validate signal profitability.

 
## 2026-12-10 — signal input integrity and dedicated signal coverage
- Signal generation now fails closed when required features are non-finite, RSI/range/book-imbalance values are outside valid bounds, ATR/volatility is invalid, timestamps lack timezone information, or support/resistance do not bracket the reference price.
- Added dedicated `tests/unit/test_signals.py` coverage for both directional paths, stop/target ordering, missing higher-timeframe confirmation and malformed feature values.
- Frontend now explicitly calls the existing score an **uncalibrated heuristic** and states that it is not a win probability. The API field remains backward-compatible; it is not reinterpreted as confidence.
- Verification for these latest commits is pending; do not infer CI success from earlier runs.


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

### BTC backtest data-integrity guard — 2026-12-10
- [x] Fail closed when an eligible one-minute backtest path is missing its first post-decision candle or contains an internal one-minute gap.
- [x] Add regression tests for both gap classes.
- [ ] Verify Python CI on the resulting branch head; no passing result is claimed for this change yet.
- [ ] Connect replay to the actual production feature → signal → risk path using historical data with venue/source provenance. Historical OHLCV alone cannot reproduce the live order-book-imbalance gate; do not synthesize that input.

- [x] Apply the same one-minute continuity requirement to the entire replay input, including periods where no signal is emitted; this prevents silent feature-history gaps.
- [ ] Verify CI against the latest branch head.

- [x] Resolve CI Ruff lint findings from the continuity guard: use itertools.pairwise for adjacent-candle/trade checks and sort test imports. Latest Python rerun pending.


### Production-path replay and expiry correctness — 2026-12-10
- [x] Add a production replay runner that invokes the existing indicator calculation, signal generator and risk evaluator in sequence.
- [x] Require timestamped historical order-book snapshots; use only the latest observation at or before each completed decision candle and enforce a 10-second default freshness limit.
- [x] Enforce single-venue provenance between the candle dataset and order-book observations; do not synthesize or blend book data.
- [x] Report decision, order-book coverage, NO_TRADE, risk rejection/approval, censored outcomes and trade statistics separately.
- [x] Correct signal expiry to a completed-candle boundary and require an actual expiry-boundary candle when no earlier stop/target is reached; truncated outcomes are censored, not marked as expired.
- [ ] Obtain and validate historical Hyperliquid BTC perpetual candle and order-book datasets with source manifests; historical replay is not yet an end-to-end research result.
- [ ] Verify Python CI after the latest fixes; latest observed failure was Ruff import ordering and a missing UTC import in production replay.

- [ ] Re-run Python CI after resolving the remaining production-replay import-block formatting finding; PostgreSQL migration/schema checks pass, but lint still blocks downstream checks.

- [x] Apply the exact Ruff formatter changes reported by CI across the seven flagged Python files and restore the normal format-check workflow command.
- [ ] Confirm final Python CI reaches mypy, pytest and pip-audit successfully.

- [x] Ruff lint and Ruff format pass on the current replay branch head.
- [x] PostgreSQL migrations and schema verification pass in CI.
- [ ] Fix two strict-mypy typing issues in signal test fixtures, then verify full pytest and pip-audit.

- [x] Resolve strict-mypy fixture errors using the `MarketRegime` Literal and a narrowly scoped type-ignore for parameterized invalid-feature mutation.
- [ ] Resolve the new Ruff import-order finding in the signal tests and verify the complete Python CI pipeline.

- [x] Ruff lint, Ruff format and strict mypy pass on the latest production replay changes.
- [ ] Correct the replay timestamp-mismatch test fixture; then confirm full pytest and pip-audit.


### Timestamped book capture and replay dataset loading — 2026-12-10
- [x] Preserve local order-book receipt time separately from snapshot/candle receipt time.
- [x] Make Hyperliquid WebSocket book observations use local message-receipt time for replay availability, while retaining exchange event time for live freshness checks.
- [x] Timestamp REST order-book snapshots after their responses arrive, not before network requests begin.
- [x] Persist quote rows by book-observation time so repeated polls of the same WebSocket book do not create duplicate historical samples.
- [x] Add a source-isolated repository loader for 1m candles and quote/book observations, with aware time bounds, exclusive end, hard row limits and no silent truncation.
- [ ] Verify new persistence/replay dataset tests and full CI.

- [x] Preserve snapshot poll receipt and local order-book receipt as separate database timestamps.
- [x] Add nullable `market_quotes.book_received_at` migration; historical replay excludes legacy quotes without a trustworthy book-receipt timestamp.
- [x] Extend database schema verification to require the new column.
- [ ] Verify migration, quote persistence, replay loader, and full Python CI.

- [x] Keep legacy quote poll timestamps separate from actual book receipt timestamps; legacy rows without the new field are excluded from historical book replay.
- [x] Normalize replay query bounds to UTC before database comparisons and require local WebSocket book receipt freshness as well as exchange event freshness.
- [ ] Verify Ruff formatting, strict typing, migration, tests and audit after these follow-up changes.

- [x] Resolve the final Ruff format difference in the repository replay-bound validation condition; migration and lint checks already passed on the previous run.
- [ ] Verify format, mypy, environment smoke tests, pytest and pip-audit on the new head.

- [x] Add application-level historical backtest orchestration over persisted, source-isolated market data.
- [x] Require full requested candle coverage, sufficient warm-up and expiry horizon, non-empty timestamped book observations, explicit execution costs and complete manual risk configuration.
- [ ] Add authenticated API access and user-facing historical run controls after service tests/CI pass.

- [x] Finalize the orchestration service's early execution-cost validation and complete-interval error reporting.
- [ ] Add authenticated API exposure and verify service through API tests.

- [x] Correct the application service's Ruff import ordering; migration and schema checks passed before lint stopped the run.
- [ ] Verify strict typing, unit tests, environment smoke tests and audit for the new orchestration service.

- [x] Apply the final Ruff formatter correction to the historical backtest repository call.
- [ ] Verify service tests and complete Python CI.


### Authenticated historical replay API — 2026-12-10
- [x] Add `POST /api/v1/backtesting/run`, protected by the existing session/bearer authentication.
- [x] Require explicit venue, aware interval, fee, spread, slippage and funding assumptions; use the selected account's existing manual risk configuration.
- [x] Return source and interval provenance, data coverage, decision/risk/censoring counters, summary metrics and trade outcomes.
- [x] Label the endpoint historical-replay-only and disclose portfolio/funding limitations; no order endpoint or live execution path added.
- [ ] Add route tests and verify full CI.


### Production replay funnel metrics — 2026-12-11
- [x] Separate actual evaluated decisions from opportunities suppressed while a prior simulated position is open.
- [x] Count risk-approved setups that do not achieve a valid next-open entry separately from completed trades.
- [x] Add regression coverage for approved signals, stop-first resolution, sequential suppression and end-of-sample censoring.
- [ ] Verify Python CI on latest branch head; do not treat running/cancelled checks as passing.

- [x] Expose the replay funnel's `suppressed_while_open` and `entry_skipped` counts through the authenticated historical backtest API; document the response semantics.
- [ ] Verify latest Python CI and frontend CI after the current commits.

- [x] Preserve the actual persisted order-book observation/receipt timestamp in historical replay snapshots; add regression coverage against timestamp substitution.
- [ ] Model live processing latency and executable quote/market impact explicitly before treating historical next-open fills as execution-realistic.

- [x] Fix same-candle retry after transient analysis failure: commit the last-analyzed key only after indicator, signal and risk calculations all succeed.
- [x] Add regression test proving a transient failure retries successfully without switching venues.


### Execution timing and delayed signal generation — 2026-12-11
- [x] Require timezone-aware `generated_at` and reject signal timestamps preceding the completed decision-candle boundary.
- [x] Exclude a partially elapsed one-minute candle when signal generation occurs after that candle opened; use the first subsequent candle open as the earliest candle-based entry.
- [x] Ensure pre-generation highs/lows in the skipped candle cannot trigger stop/target outcomes for a position that did not yet exist.
- [x] Add regression tests for delayed generation, no later executable candle, naive timestamps and invalid generation chronology.
- [ ] Verify Python CI on the resulting branch head.
- [ ] Extend historical replay with actual processing-latency/decision timestamps and quote-level executable prices; the current production replay still decides at candle boundaries.


### Historical replay data coverage report — 2026-12-11
- [x] Add source-isolated historical candle/order-book coverage calculation with minute-gap and invalid-record detection.
- [x] Measure fresh same-venue book availability at candidate replay decision boundaries (not strategy evaluations; open-position suppression is strategy-dependent) using the configured freshness ceiling.
- [x] Expose the report through authenticated `GET /api/v1/backtesting/coverage` with explicit source and interval parameters.
- [x] Add service tests for complete coverage, missing candles, stale order-book observations and cross-venue book rejection.
- [ ] Verify latest Python CI and frontend CI; endpoint is not yet staging-verified.
- [x] Add authenticated route-level API tests for success, missing authentication and invalid venue.
- [ ] Verify against persisted staging data after backend deployment.


## BTC engineering update — 2026-12-13

- [x] Replace the API coverage route tests' dependency on Starlette TestClient/httpx2 with a small direct ASGI request harness; this keeps the test-only path independent of an additional HTTP client package.
- [x] Correct the Ruff formatting finding from the first harness run.
- [x] Improve Hyperliquid chart recovery: if the WebSocket remains open but candle updates stop for more than 15 seconds, close the stale connection and let the existing reconnect/backoff path establish a fresh subscription. The timeout also covers a socket that opens but never delivers its first valid candle.
- [ ] Verify Python CI and frontend CI on the latest branch head; checks are running and no pass is claimed yet.
- [ ] Add an automated chart-level regression test for stale-feed reconnection and continue portfolio-aware replay/risk accounting.


### Compounded portfolio replay — 2026-12-13
- [x] Add sequential portfolio accounting using current simulated equity after each closed trade.
- [x] Recalculate quantity from actual next-open fill, stop distance, risk fraction and maximum notional fraction.
- [x] Expose per-trade quantity/notional/risk/PnL/equity before and after, plus portfolio return and percentage drawdown in the authenticated replay response.
- [x] Add tests for compounding, dynamic sizing, risk/notional caps, percentage drawdown, invalid capital/limits and stopping after equity depletion.
- [x] Add production-replay assertions proving portfolio accounting is connected to the production signal/risk replay path.
- [ ] Verify latest Python CI (strict typing, unit tests, environment smoke tests and dependency audit) on the current head; no pass claimed yet.
- [ ] Extend the model with historical funding events and derivatives margin/liquidation assumptions before interpreting results as exchange-account performance.
- [ ] Obtain source-manifested historical Hyperliquid candle and order-book data and run walk-forward/untouched holdout validation.


### Dynamic-equity risk gate — 2026-12-13
- [x] Feed current simulated equity into each subsequent production replay risk evaluation.
- [x] Apply completed trade PnL to running equity before evaluating the next eligible signal.
- [x] Add a regression assertion that consecutive losing trades reduce the capital used by later risk checks.
- [ ] Verify Python CI and frontend CI on the latest head.


- [ ] Add intratrade mark-to-market equity and adverse-excursion tracking; current portfolio drawdown is closed-trade realized only.


### Production replay exit-boundary lockout correction — 2026-12-13
- [x] Compare the completed-candle decision timestamp, rather than the candle opening timestamp, against the previous trade exit time.
- [x] Preserve conservative boundary semantics: suppress a decision exactly at the exit timestamp; allow the next completed-candle decision.
- [x] Update the controlled replay fixture to expect three suppressed opportunities, four strategy/risk evaluations, three completed trades and one final censored setup.
- [x] Verify the fourth risk evaluation uses equity after the three completed losses (approximately 9,940.11992 from 10,000 initial capital).
- [ ] Verify Python CI, including strict MyPy, pytest and dependency audit, on the latest branch head.
- [ ] Reassess execution timing with historical processing latency and quote-level executable fills; this correction does not remove the existing idealized candle-boundary assumption.



### Historical funding and quote-level execution realism — 2026-12-13
- [x] Record venue-specific historical funding endpoints and data semantics for Hyperliquid BTC and Binance USDⓈ-M BTCUSDC perpetual.
- [x] Specify venue-specific signed funding cashflow and event-time boundaries: Hyperliquid requires historical oracle price (not mark price); Binance USDⓈ-M uses event mark price returned with funding history.
- [x] Specify same-venue, timestamp-causal quote selection and side-correct executable prices; prohibit future quotes and fabricated fills.
- [x] Add a venue-aware funding-event domain model with explicit Hyperliquid-oracle versus Binance-mark price basis and signed long/short cashflow calculation.
- [x] Implement Hyperliquid `fundingHistory` and paginated Binance USDⓈ-M BTCUSDC `fundingRate` adapters with timestamp, instrument, venue, order and event validation.
- [x] Persist historical funding events, raw payload, rate type, retrieval time and optional venue-correct reference price through migration `0004_historical_funding_events`; add source-isolated historical retrieval.
- [ ] Implement complete funding-event and reference-price coverage validation; Hyperliquid's public funding history does not provide historical oracle prices, so a separately verified historical oracle series or account-specific funding ledger is still required.
- [ ] Integrate exact timestamped funding cashflows into production replay/API; the current replay still uses the explicit flat funding-cost assumption.
- [ ] Measure actual persisted quote cadence and coverage before setting execution freshness assumptions.
- [ ] Implement timestamped quote selection, side-correct fills and explicit stale/missing-quote behavior.
- [ ] Add latency, depth/partial-fill and market-impact sensitivity only where source data supports the model.
- [ ] Add intratrade mark-to-market equity and adverse-excursion tracking; keep it distinct from realised drawdown, margin breach and liquidation.
- [ ] Run source-manifested walk-forward and untouched holdout validation only after historical funding and execution-data gates pass.

### Comprehensive event-aware market intelligence — owner clarification, 2026-12-13
The owner clarified that the target is a strong integrated trading-analysis system that researches the full relevant context and generates defensible LONG/SHORT/NO TRADE signals. This is an elaboration of the already-authorized BTC news/catalyst and market-intelligence scope, not permission to add providers, paid services, assets or live execution.

- [ ] Define the BTC event/news intelligence pipeline: source registry, source reliability tiers, polling/streaming cadence, publication/update/retrieval timestamps, deduplication, correction handling and outage/freshness states. Do not add a provider without required approval.
- [ ] Implement source-grounded breaking-event ingestion for approved sources, with URL and timestamp provenance and prompt alerting for potentially market-moving developments.
- [ ] Add corroboration and claim classification: confirmed, independently corroborated, unconfirmed, disputed, corrected, stale or false; retain evidence and uncertainty rather than treating headlines as facts.
- [ ] Build event-to-market impact analysis: affected asset/venue/protocol, causal mechanism, likely horizon, severity/uncertainty and possible second-order effects.
- [ ] Correlate event timelines with market response: price/returns, volume, volatility, spreads, liquidity/order book, funding/open interest and cross-market moves where reliable data exists; preserve causal timestamps and avoid look-ahead leakage.
- [ ] Integrate event evidence with technical, multi-timeframe, market-structure, derivatives, macro and sentiment analysis in one signal-decision pipeline; record supporting/opposing evidence, thesis invalidation and NO TRADE rationale.
- [ ] Add tests for delayed/out-of-order news, duplicate reports, corrections, contradictory sources, stale feeds, source outages, false-positive headlines and event/market timestamp leakage.
- [ ] Evaluate event detection latency, source coverage, event classification quality and incremental out-of-sample signal value separately; do not claim profitability from headline examples or in-sample results.
- [ ] Add UI visibility for catalyst timeline, source links/timestamps, verification status, impact assessment, confidence/uncertainty and how each event affected the signal.
- [ ] Keep the current PR #7 historical replay/portfolio simulator clearly labelled as one research component; do not let it substitute for the broader live market-intelligence system or claim it validates event-driven profitability.

### Final-censored-setup fixture correction — 2026-12-13
- [x] Correct the replay regression fixture so the final setup's remaining candle touches neither stop nor target and cannot reach expiry; this tests true end-of-sample censoring rather than a completed stop-out.
- [ ] Verify Python CI and frontend CI on the latest branch head, including strict typing, tests, database checks and dependency audit.
- [ ] Preserve the existing production replay behavior unless further evidence identifies a production-code defect.



### Causal quote execution primitives — 2026-12-13
- [x] Add a standalone, venue-isolated historical quote model with strict timestamp/order validation.
- [x] Select the latest same-venue quote observed no later than simulated order arrival; reject future-only, stale, cross-venue and non-monotonic histories.
- [x] Add conservative side-correct top-of-book price selection: LONG entry ask/exit bid; SHORT entry bid/exit ask.
- [x] Add deterministic unit tests for causal selection, stale/missing quote rejection, venue isolation, ordering and all four bid/ask execution sides.
- [ ] Measure persisted quote cadence and coverage before integrating the primitive into replay or choosing a freshness threshold.
- [x] Integrate quote-level fills into a separate production BTC replay entry point, reusing the actual indicator, signal-generation and risk-approval pipeline with causal same-venue quote execution. Existing candle replay remains available as a comparison baseline.

- [x] Harden quote selection to validate the complete supplied history (including records after arrival) and reject unsupported direction/action values; added regression tests. CI verification pending on latest branch head.


### Quote-driven signal path evaluator — 2026-12-13
- [x] Add a standalone event-driven quote evaluator for directional signals using simulated order-arrival latency and the latest causal same-venue quote for entry.
- [x] Trigger stop/target exits from the executable side of subsequent quote observations: LONG exits use bid; SHORT exits use ask. If neither is touched, use the latest fresh causal quote at expiry.
- [x] Apply adverse per-side slippage and fees without double-counting the spread already embedded in observed bid/ask; reject a non-zero separate spread assumption.
- [x] Fail closed on stale/missing entry or expiry quotes, cross-venue history, invalid timing and unsupported execution assumptions.
- [x] Add tests for LONG/SHORT entry and exit sides, stop/target triggers, expiry marking, latency, stale/future/cross-venue data, spread double-counting and explicit costs.
- [ ] Verify latest Python CI, strict typing and tests before marking this implementation verified.
- [ ] Measure persisted quote cadence/depth coverage and calibrate latency/freshness assumptions from real collected data.
- [x] Add `replay_production_quote_signal_series()` as a separate integrated research path; preserve the existing candle replay unchanged for side-by-side comparison. Integration tests cover signal/risk execution, position suppression, censored quote coverage and portfolio accounting.
- [ ] Add depth-aware partial-fill and impact modelling only where historical data supports it.
- [x] Apply the configured order latency to both entry and exit: after a stop/target trigger, select the latest causal quote at simulated exit arrival; at expiry, submit the exit at expiry and select the latest quote available at expiry plus latency. Added regression coverage for the exit-latency window.
- [x] Add source-isolated `historical_execution_quotes()` persistence retrieval using explicit book-receipt timestamps, exclusive end bounds, bounded queries, chronological validation and fail-closed handling; legacy rows without a book timestamp are excluded rather than assigned synthetic times.
- [x] Preserve aggregate bid/ask depth semantics in the quote domain model; these fields are not represented as guaranteed executable top-level size.
- [ ] Verify the integrated quote replay and complete quote suite in CI, including strict MyPy and all tests; do not mark verified until all checks pass.

### Integrated quote-driven production BTC replay — 2026-12-18
- [x] Add `replay_production_quote_signal_series()` as a separate path that reuses real indicator calculation, signal generation, risk approval, open-position suppression and sequential portfolio accounting.
- [x] Feed signal generation from fresh causal same-venue quote snapshots and evaluate approved setups using quote-level bid/ask fills, configured entry/exit latency, explicit fees and adverse slippage.
- [x] Preserve the candle-based production replay unchanged as a comparison baseline; do not silently change its execution assumptions.
- [x] Reject static funding-bps assumptions in the quote-driven path until event-specific venue funding can be calculated exactly. Hyperliquid events without historical oracle prices remain ineligible for exact funding cashflow.
- [x] Add an integration test for the real signal/risk/portfolio pipeline, stop exits, position suppression and a censored end-of-sample setup.
- [ ] Pass strict MyPy, full pytest, PostgreSQL checks, smoke tests and dependency audit on the latest PR head.
- [ ] Measure actual persisted quote cadence, stale gaps and venue coverage before choosing operational freshness/latency defaults.
- [ ] Add exact venue funding cashflows, intratrade mark-to-market drawdown, margin/liquidation constraints and depth/partial-fill modelling only after data requirements are met.
- [ ] Expose this replay path through a research API only after data coverage and execution semantics are validated; it is not a live order path.


### Timestamped BTC news and catalyst intelligence foundation — 2026-12-18
- [x] Add immutable, source-attributed catalyst records with publication/observation timestamps, BTC relevance, severity, source reliability and explicit verification status.
- [x] Add an as-of assessment function that excludes information not yet published/observed, decays stale catalysts, discounts unverified/disputed/false claims, deduplicates repeat reporting by publisher and preserves independent corroboration.
- [x] Detect materially conflicting bullish/bearish event evidence and report `CONFLICTED` rather than forcing a directional conclusion.
- [x] Add deterministic tests for causality, source corroboration, duplicate suppression, verification weighting, conflict and invalid data.
- [ ] Connect no-cost public news/event ingestion with provenance, polling cadence, retry/rate-limit handling and source-health monitoring; no new paid provider without owner authorization.
- [ ] Add event classification and factual verification pipeline, then replay catalyst availability against historical market data without look-ahead.
- [ ] Integrate catalyst assessments into a separate multi-factor signal-fusion layer only after news ingestion and historical event-time coverage are validated. Do not allow unverified headlines to override risk controls or produce live orders.


### Public RSS/Atom news-feed parsing foundation — 2026-12-18
- [x] Add a bounded, network-independent parser for RSS 2.0 and Atom 1.0 feeds using standard-library XML parsing.
- [x] Preserve publisher, article identity, canonical HTTP(S) URL, publication timestamp and first-observed timestamp.
- [x] Reject oversized feeds, DTD/entity declarations, invalid XML, credential-bearing/non-HTTP URLs and invalid timestamp/limit configuration; skip malformed, duplicate and future-dated entries with an explicit skipped count.
- [x] Add deterministic parser tests for RSS, Atom namespaces, first-seen time, malformed/future entries, unsafe URLs, duplicate IDs and payload bounds.
- [ ] Implement controlled network retrieval with source allowlists, strict timeouts, redirect validation, response-size limits, retry/backoff and rate-limit handling; parser itself deliberately performs no network access.
- [ ] Persist raw feed/article provenance and normalized event links; add source-health and polling-lag monitoring.
