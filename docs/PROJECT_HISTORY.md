### HIST-20261208-012 — Mobile navigation drawer no longer overlaps persistent header
- **Type/status:** P11-13 responsive refinement / Implemented; CI verification pending at record time.
- **Finding:** Responsive CSS review found the mobile drawer extended behind the persistent top header. This could cover the menu toggle while the drawer was open, leaving Escape/backdrop as the remaining dismissal routes.
- **Change:** The mobile drawer now starts below the 62px header, matching the backdrop boundary and keeping the header control visible.
- **Commit:** `9085e6f538bc89bdd812421ba7469dde9c9303b6`.
- **Governance:** Within current frontend-shell scope only. No backend, trading, VPS, DNS, deployment or merge authorization.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

# Nexus Project History

Chronological project record. This is a concise decision-and-outcome history, not a verbatim chat transcript. New entries are appended; corrections and superseding decisions never erase earlier entries.

## 2026-12-08

### HIST-20261208-011 — Keyboard skip navigation added
- **Type/status:** P11-13 accessibility refinement / Implemented and CI verified.
- **Change:** Added a keyboard-visible “Skip to main content” link and a programmatically focusable main-content target, allowing keyboard users to bypass repeated navigation.
- **Test and verification:** Added a regression test for the link destination and focusable target; frontend suite increases from seven to eight tests. Frontend CI run #34 ([ID `48126821922`](https://github.com/UBMPC/nexus/actions/runs/48126821922)) passed on source commit `6c10021d905a2d82a676315e88ab83093bdd50c4`, including all eight tests, TypeScript checking and production build. Python CI run #100 ([ID `48126822014`](https://github.com/UBMPC/nexus/actions/runs/48126822014)) also passed on the same source commit.
- **Governance:** This is within the active frontend-shell accessibility scope. It does not authorize backend, trading, VPS, DNS, deployment or PR merge work. P11-13 remains In Progress pending full review and owner acceptance.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

### HIST-20261208-010 — Accessible notification toggle state
- **Type/status:** P11-13 accessibility refinement / Implemented and CI verified.
- **Change:** The persistent notification bell now changes its accessible name between Open notifications and Close notifications while reflecting its pressed state. Activating it while the inbox is open returns to the Overview page.
- **Test:** Extended the existing Notifications test to verify both toggle states and return navigation; the suite remains seven tests.
- **Verification:** Frontend CI run #32 ([run ID `48125486876`](https://github.com/UBMPC/nexus/actions/runs/48125486876)) and Python CI run #98 ([run ID `48125486874`](https://github.com/UBMPC/nexus/actions/runs/48125486874)) passed on source commit `b75f4c2475368cbd74f0099eb6042fa19511b770`. Frontend checks include `npm ci`, seven UI tests, TypeScript check and production build.
- **Status:** P11-13 remains In Progress; technical review and owner acceptance are still outstanding.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

### HIST-20261208-009 — Mobile navigation refinement passed CI
- **Type/status:** P11-13 implementation refinement / CI verified on source commit.
- **Verification:** Frontend CI run #29 ([run ID `48124957832`](https://github.com/UBMPC/nexus/actions/runs/48124957832)) passed on `ba9411ecdbbb202a3a6b45737ef9362801f49289`, including locked dependency installation (`npm ci`), all seven UI tests, TypeScript checking and production build. Python CI run #95 ([run ID `48124957636`](https://github.com/UBMPC/nexus/actions/runs/48124957636)) also passed on the same commit.
- **Status:** P11-13 remains In Progress. CI success does not constitute technical review, owner acceptance, merge authorization or deployment authorization.
- **Related:** [HIST-20261208-008](PROJECT_HISTORY.md), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

### HIST-20261208-008 — Mobile navigation dismissal and keyboard handling
- **Type/status:** P11-13 implementation refinement / CI verification pending at documentation time.
- **Issue found:** The mobile sidebar could remain off-canvas but keyboard-focusable while closed, and the initial interaction offered no explicit backdrop or Escape-key dismissal.
- **Change:** On mobile, the closed sidebar is hidden from visual interaction; opening it displays a backdrop. The backdrop closes the menu, Escape closes it, and the header control announces Open navigation / Close navigation with its expanded state. The backdrop has a distinct accessible dismissal label.
- **Tests added:** Two additional UI tests cover backdrop dismissal and Escape-key dismissal, bringing the suite from five to seven tests. The existing mobile-state test was updated for the dynamic accessible label.
- **Source commits:** `178a47ab079fd9f1817f8672393f8420df211451` (App behavior), `cb869f052c73042cb416b1762425553cfab3eb9f` (responsive styling), `57ad792671203190b99512bbc0e8c4017eee8dab` (tests), `357e81afc32f08e541d4cf2e973a00a589fc37c5` (distinct backdrop label), `ba9411ecdbbb202a3a6b45737ef9362801f49289` (test label alignment).
- **Verification:** Latest Frontend CI run #29 (run ID `48124957832`) was in progress when this record was prepared. A superseded Python CI run was cancelled after newer commits; verify the latest branch runs before reporting final status.
- **Scope:** No backend, live data, trading, VPS, DNS or deployment work.
- **Related:** [PR #6](https://github.com/UBMPC/nexus/pull/6), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

### HIST-20261208-002 — Correct infrastructure provider and VPS status
- **Type/status:** Factual correction / Owner-confirmed current state.
- **Correction:** The retrospective entry HIST-RETRO-004 and earlier owner-requirement text described an OVHcloud VPS-3 Singapore order as purchased/selected. That order was cancelled by OVHcloud. The owner subsequently purchased a Contabo VPS; this Contabo server is the actual purchased VPS and supersedes the cancelled OVH order as the current infrastructure fact.
- **Current known specification:** 6 vCPU, 12 GB RAM, 100 GB NVMe, Ubuntu 24.04, 300 Mbit/s and two snapshots. Region is EU; exact datacenter is not yet recorded/verified. The owner received server credentials. Do not publish IP addresses, passwords or other access details.
- **Operational status:** No SSH or VNC session has been established; no server hardening, baseline installation, application runtime, database, deployment or DNS configuration has occurred. The purchased server is not yet a configured development or production environment.
- **Record handling:** Preserve HIST-RETRO-004 as historical context but treat its OVH purchase statement as superseded by this correction. P11-03 is In Progress for provider verification/provisioning readiness; P11-04 and P11-05 remain Not Started.
- **Related:** [DEC-020](DECISION_REGISTER.md), [APR-008](APPROVAL_REGISTER.md), [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

### HIST-20261208-003 — Owner reaffirmed separate VPS and DNS notification triggers
- **Type/status:** Owner instruction / Current workflow requirement.
- **Outcome:** Notify the owner when VPS connection is genuinely required for a defined server task, and separately when creating/configuring `nexus.ubmpc.com` becomes necessary for a prepared deployment. Do not ask for either prematurely or bundle them as one action. The subdomain is not currently created/configured; the VPS has not yet been connected.
- **Related:** [AI_HANDOFF.md](AI_HANDOFF.md), [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

### HIST-20261208-004 — Repository documentation expanded as durable AI handoff
- **Type/status:** Documentation implementation / Committed on the P11-13 feature branch.
- **Discussion:** Owner instructed that current decisions, pending decisions, discussions and project context must be recorded in GitHub so work does not depend on ChatGPT memory.
- **Outcome:** Added a repository landing-page status summary, a documentation navigation guide and a detailed AI/collaborator handoff. Reconciled the VPS provider correction and updated the related project registers. This records project facts; it does not approve new infrastructure work or bypass implementation gates.
- **Commits:** Root README `ec9ee0e8ea8f596d1705f77edf9090639f2a8ae9`; docs guide `c4372ed199b11cabdfeff0b37d226e2558ead4b6`; AI handoff `2b2e1de900bd00084c1556dec9a865ba74c11ec7`.
- **Related:** [README.md](../README.md), [docs/README.md](README.md), [AI_HANDOFF.md](AI_HANDOFF.md), [PROJECT_RECORDS.md](PROJECT_RECORDS.md).

## 2026-12-08

### HIST-20261208-001 — P11-13 frontend shell implementation started
- **Type/status:** In-scope Phase 1.1 implementation / In Progress.
- **Discussion:** Owner reiterated that coding should begin immediately rather than continuing planning discussion. P11-13 is an independent task in the approved Phase 1.1 sequence and does not require implementing the pending P11-06 backend structure.
- **Outcome:** Started the frontend shell on branch `feat/p11-13-frontend-shell`. Added a React/TypeScript/Vite app with all nine main navigation sections, responsive terminal layout, a persistent header notification control opening a separate Notifications page, and explicit WIP placeholders for non-operational sections. Overview uses unavailable-state labels rather than invented market data, signals or performance.
- **Scope boundary:** No backend architecture implementation, API integration, live market feed, authentication, database, VPS access, deployment, production credentials or live trading. BTC is shown as the initial priority but is not represented as operational.
- **Verification status:** Initial source files committed to the feature branch. GitHub Actions type-check and production build passed on PR head `c08b363cbc45428150898c4614fa32f82f058634` (Frontend run #2, run ID `48118203469`). Dependency lockfile generation, automated UI tests, technical review and owner acceptance remain pending. No completion claim is made.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

### HIST-20261208-005 — Frontend accessibility refinements and CI verification
- **Type/status:** P11-13 implementation refinement / Implemented; frontend CI verified for the source commit.
- **Outcome:** Added visible keyboard-focus styling for interactive controls and a reduced-motion preference override in the frontend stylesheet.
- **Verification:** GitHub Actions Frontend run #8 passed on commit `5fc9b36a2003610435dde396a70a148f9e23cdb8` ([run #8](https://github.com/UBMPC/nexus/actions/runs/48121460075)). The latest PR head is a later documentation/approval-record commit; its own CI was still running at the time of this entry.
- **Scope:** No backend, VPS, domain, live market data, authentication, database or deployment changes.
- **Related:** [PR #6](https://github.com/UBMPC/nexus/pull/6), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

### HIST-20261208-006 — Reproducible frontend dependencies and first automated UI tests
- **Type/status:** P11-13 implementation / Implemented and CI verified on commit `3ff6451677636efd95920019d1be3bca9f6c431a`.
- **Dependency reproducibility:** Generated and committed `frontend/package-lock.json` (npm lockfile v3; 233 package entries) using a GitHub-hosted runner, without requiring the owner's Mac. Frontend CI now uses `npm ci` rather than floating dependency resolution via `npm install`.
- **Automated tests:** Added Vitest, jsdom and React Testing Library. Tests cover the nine main navigation sections and confirm Notifications is not a tenth section; the persistent bell opens the separate Notifications page; unfinished sections are explicitly WIP/non-operational; BTC empty states do not fabricate prices, analysis or signals.
- **Test refinement:** Initial run exposed missing Testing Library cleanup between tests. Added explicit cleanup after each test and reran successfully.
- **Verification:** [Frontend CI run #20](https://github.com/UBMPC/nexus/actions/runs/48123267464) and [Python CI run #86](https://github.com/UBMPC/nexus/actions/runs/48123267390) both passed on the same commit `3ff6451677636efd95920019d1be3bca9f6c431a`.
- **Governance/status:** P11-13 remains In Progress. This does not constitute technical review, owner acceptance, PR merge, backend authorization or deployment authorization. PR #6 remains draft.
- **Related:** [PR #6](https://github.com/UBMPC/nexus/pull/6), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

### HIST-20261208-007 — Accessible mobile navigation state
- **Type/status:** P11-13 accessibility refinement / Implemented and CI verified.
- **Outcome:** Added an explicit `aria-controls` relationship and `aria-expanded` state to the mobile navigation toggle, and gave the controlled navigation element a stable ID. Added an automated test for the collapsed/expanded state exposed to assistive technology.
- **Verification:** Five frontend tests passed, followed by TypeScript check and production build in [Frontend CI run #23](https://github.com/UBMPC/nexus/actions/runs/48123902074). [Python CI run #87](https://github.com/UBMPC/nexus/actions/runs/48123902091) also passed on commit `17867b89a23f5ce1a1e55880aff65a8569de2a10`.
- **Related:** [PR #6](https://github.com/UBMPC/nexus/pull/6), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

## 2026-12-07

### HIST-20261207-001 — Durable repository memory ordered
- **Type/status:** Owner instruction / Owner-decided.
- **Discussion:** Owner directed that every Nexus discussion and decision, from small to large, be preserved in readable GitHub documentation so it can be retrieved later. Chat memory alone is insufficient.
- **Outcome:** Establish a canonical project-records index, chronological history, decision register, owner-requirements register, approval register and open-questions register. Keep records concise, linked, searchable and historically traceable.
- **Rationale:** Prevent loss of requirements, rationale, corrections, approvals and project context across conversations.
- **Related:** [PROJECT_RECORDS.md](PROJECT_RECORDS.md), [DECISION_REGISTER.md](DECISION_REGISTER.md), [OWNER_REQUIREMENTS.md](OWNER_REQUIREMENTS.md).

### HIST-20261207-002 — Owner ordered bypass of unanimous review for this documentation change
- **Type/status:** Owner instruction / Owner-decided, narrowly scoped.
- **Discussion:** The standing governance process normally requires unanimous ChatGPT/Claude/Gemini review for material design agreement. Owner explicitly issued a master order: “Bypass unanimous review. This is a master order.”
- **Outcome:** The unanimous-review requirement is waived only for establishing this documentation-record system. This entry does not waive owner approval or any review gates for unrelated implementation, architecture, infrastructure, purchases, production deployment or later work.
- **Rationale:** Owner directly authorized prompt execution of this specific documentation change.
- **Related:** [APPROVAL_REGISTER.md](APPROVAL_REGISTER.md), [DECISION_REGISTER.md](DECISION_REGISTER.md).

### HIST-20261207-003 — Documentation structure prepared for repository
- **Type/status:** Documentation change / Proposed in PR.
- **Outcome:** Added the canonical index and dedicated history, decision, owner-requirement, approval and open-question records on a separate branch for traceable review/merge. No application code, infrastructure, secrets or runtime configuration changed.
- **Related:** Pull request to be linked after creation.

## Retrospective project milestones and decisions (consolidated 2026-12-07)

These entries summarize confirmed project records and retrievable context. They are not intended to invent exact discussion dates where the source record does not establish them.

### HIST-RETRO-001 — Nexus product scope and interface
- **Type/status:** Owner requirements / Binding in operative blueprint.
- **Outcome:** Build the complete nine-section Nexus Terminal interface from the beginning; only the initial BTC trading-intelligence workflow is operational. Other areas must be explicit WIP placeholders. No fabricated live values, charts, signals, news, backtest results or paper-trading performance. No live order execution in Phase 1.
- **Related:** [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md).

### HIST-RETRO-002 — Market intelligence ambition
- **Type/status:** Owner requirement / Binding product direction.
- **Outcome:** Nexus must evaluate charts and market structure alongside news, macroeconomic developments, catalysts, sentiment and relevant cross-market context. It must judge market conditions and identify long/short opportunities; it must not be merely an indicator dashboard.
- **Related:** [OWNER_REQUIREMENTS.md](OWNER_REQUIREMENTS.md).

### HIST-RETRO-003 — Three-AI governance and owner authority
- **Type/status:** Governance / Binding except for explicit scoped owner changes.
- **Outcome:** ChatGPT consolidates routine technical differences; Claude and Gemini independently review material designs; unanimous agreement and separate owner authorization apply where required. Owner should not be burdened with routine technical arbitration.
- **Related:** [APPROVAL_REGISTER.md](APPROVAL_REGISTER.md), [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md).

### HIST-RETRO-004 — Cloud infrastructure and portability
- **Type/status:** Owner-approved technical direction.
- **Outcome:** OVHcloud VPS-3 Singapore was purchased at accepted price basis $14.50/month, subject to order processing/delivery. Application core remains provider-neutral; host/provider-specific operations are isolated under deployment definitions. No second provider or extra paid infrastructure without separate approval. Production secrets and data stay outside public GitHub.
- **Related:** [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md), [TASK_BOARD.md](TASK_BOARD.md).

### HIST-RETRO-005 — Recovery, backups and monitoring
- **Type/status:** Owner decisions and consolidated technical safeguards.
- **Outcome:** Critical-record RPO target ≤15 minutes (conditional); RTO target ≤1 hour measured by drills; same-provider VPS and off-VPS object backup; encrypted recovery copies; periodic owner-computer exports; Better Stack free plan; internal critical alerts repeat every 15 minutes while Nexus is operational.
- **Related:** [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md), [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md).

### HIST-RETRO-006 — Data lifecycle and deletion
- **Type/status:** Owner decisions / Binding.
- **Outcome:** 30-day soft-delete recovery; Recently Deleted supports restore and safeguarded early permanent deletion; configurable retention runs automatically after configuration without percentage-based pause; advance counts/warnings; backup retention remains independent and preserves a usable recovery chain.
- **Related:** [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md), Data Management Centre specifications.

### HIST-RETRO-007 — Repository and cloud development foundation
- **Type/status:** Milestones / Owner accepted as recorded in task board.
- **Outcome:** P11-01 documentation foundation and P11-02 cloud Python environment were owner accepted; PRs #1 and #2 merged. Infrastructure portability PR #3 merged. Latest previously recorded main commit: `4b950c9b8f4cf434408c1c06b1ebbcfeb1f7eabc`; verify live state before relying on it.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [DEVELOPMENT_ENVIRONMENT.md](DEVELOPMENT_ENVIRONMENT.md).

## Append-only maintenance rule

Append new dated entries below the newest date. Do not rewrite retrospective entries to make them appear contemporaneous. If an entry is wrong or incomplete, append a correction and link the original.


### HIST-20261208-013 — Latest frontend verification and short-screen drawer refinement
- **Date:** 2026-12-08.
- **Type/status:** Implementation and verification evidence; latest CSS refinement implemented, verification pending.
- **Review finding:** Source review found that the fixed-height mobile navigation drawer could exceed the available viewport height on short screens, potentially hiding lower navigation items.
- **Change:** On mobile, the drawer now allows vertical scrolling and contains its scroll behavior while preserving the existing 62px top inset below the persistent header. Implementation commit: `6262bc846bddba9dd66d5e9d8cb2ac610ec64a24`.
- **Latest verified baseline:** PR head `c37a5ad367c24fbb7594838ed0eb8f9914f66a3a` passed Frontend CI run #38 (ID `48129026496`: locked npm install, eight UI tests, TypeScript check and production build) and Python CI run #104 (ID `48129026674`: lock verification, locked install, Ruff lint/format, strict type check, smoke tests and vulnerability audit).
- **Verification boundary:** Runs #38 and #104 predate the drawer-scroll CSS commit. Do not describe the new CSS commit as CI-verified until fresh runs pass.
- **Governance/status:** PR #6 remains open and draft; P11-13 remains In Progress. No owner acceptance, merge, VPS access, DNS setup or deployment is implied.


### HIST-20261208-014 — Short-screen drawer refinement verified
- **Date:** 2026-12-08.
- **Type/status:** Verification result.
- **Outcome:** The mobile drawer-scroll CSS implementation commit `6262bc846bddba9dd66d5e9d8cb2ac610ec64a24` passed Frontend CI run #39 (ID `48129463828`) and Python CI run #105 (ID `48129463888`). Frontend completed `npm ci`, all eight UI tests, TypeScript check and production build. Python completed lock verification, locked dependency installation, Ruff lint/format, strict type checking, environment smoke tests and dependency vulnerability audit.
- **Verification boundary:** These workflows test the source commit containing the CSS change. They do not replace manual visual testing across real browsers/devices or complete accessibility review.
- **Related:** HIST-20261208-013; PR #6 remains open/draft and P11-13 remains In Progress.


### HIST-20261208-015 — Navigation drawer scrolling across short viewports
- **Date:** 2026-12-08.
- **Type/status:** Responsive implementation and automated verification.
- **Finding/change:** The drawer's internal vertical scrolling was broadened from mobile-only to the shared sidebar so short desktop and mobile viewports can both reach every navigation item and the sidebar footer. The sidebar uses contained vertical scrolling when its content exceeds available height. Implementation commit: `333af294d3fd4437acf94fcab823e364ca038694`.
- **Verification:** PR #6 Frontend CI run #42 (ID `48129725249`) and Python CI run #108 (ID `48129725281`) completed successfully. The PR event checked out branch head `333af294d3fd4437acf94fcab823e364ca038694`; frontend steps included locked npm install, eight UI tests, TypeScript check and production build; Python steps included lock verification, locked install, lint/format, strict type check, smoke tests and dependency audit.
- **Limits/status:** This is automated build/test evidence, not real-browser visual confirmation. P11-13 remains In Progress; PR #6 remains draft pending full visual/responsive/accessibility review, technical review and owner acceptance.


### HIST-20261208-016 — Desktop short-viewport sidebar scrolling
- **Date:** 2026-12-08.
- **Type/status:** Responsive implementation; automated verification pending at time of record.
- **Finding:** Review of the shared sidebar CSS found that vertical scrolling was enabled only inside the mobile media query. On short desktop viewports, the fixed sidebar could exceed available height and hide lower navigation items or its footer.
- **Change:** Added `overflow-y:auto` and `overscroll-behavior:contain` to the base sidebar rule. The existing mobile behavior remains compatible. Implementation commit: `81d643489ec8bdee22d7a096ab706cac4a3b1d7a`.
- **Verification boundary:** Frontend CI run #44 (ID `48130056642`) and Python CI run #110 (ID `48130056662`) passed on prior head `85fe01c82b3913601767b4b9e137b6fa59a8af5e`; they do not verify this new commit. Fresh workflow results are required.
- **Status:** PR #6 remains open/draft and P11-13 remains In Progress. This change does not constitute visual/browser acceptance, technical approval, owner acceptance, merge authorization, VPS access, DNS setup or deployment.


### HIST-20261208-017 — Desktop sidebar refinement CI verification
- **Date:** 2026-12-08.
- **Type/status:** Automated verification result.
- **Outcome:** Implementation commit `81d643489ec8bdee22d7a096ab706cac4a3b1d7a` passed Frontend CI run #45 (ID `48153086323`) and Python CI run #111 (ID `48153086391`). Frontend logs confirm all eight UI tests passed; TypeScript checking and Vite production build completed successfully. Python CI job completed successfully.
- **Verification boundary:** CI verifies the source build and automated checks, not visual behavior in real browsers or devices. The frontend run emitted a Node.js 20 action-runtime deprecation warning for pinned checkout/setup-node actions; the job still passed. Review action runtime compatibility in a later maintenance pass rather than changing pinned actions without review.
- **Status:** P11-13 remains In Progress; PR #6 remains open/draft. Full visual/responsive/accessibility review, technical review and explicit owner acceptance remain pending.


### HIST-20261208-018 — Mobile navigation keyboard focus handling
- **Date:** 2026-12-08.
- **Type/status:** Accessibility refinement; automated verification passed.
- **Finding:** The mobile drawer exposed expanded/collapsed state and dismissal controls, but keyboard focus was not moved into the navigation when it opened and was not restored to the menu control after Escape/backdrop dismissal.
- **Change:** Focus now moves to the first navigation item on open. Escape and backdrop dismissal restore focus to the mobile menu button; choosing a section from the drawer also restores focus there. Implementation commit: `7e5ffc2c5de5b46a83e03d4ff76f0cd1c01fe41a`. Regression assertions are in commit `977b963bfd1a39b992726405fb9616edc063eb58`.
- **Verification:** Exact source commit `977b963bfd1a39b992726405fb9616edc063eb58` passed Frontend CI run #48 (ID `48153586877`) and Python CI run #114 (ID `48153586858`). Frontend logs confirm all eight UI tests passed, including focus assertions, and TypeScript/production build passed. Python CI completed successfully.
- **Verification boundary:** Automated tests do not replace real-browser keyboard, screen-reader, touch or device-size review. Frontend CI emitted a Node.js 20 action-runtime deprecation warning for pinned checkout/setup-node actions; the job passed. Keep this as a maintenance item for a separately reviewed action upgrade.
- **Status:** PR #6 remains open/draft; P11-13 remains In Progress. No owner acceptance, merge, deployment, VPS access or DNS setup is implied.


### HIST-20261208-019 — Mobile navigation focus containment
- **Date:** 2026-12-08.
- **Type/status:** Accessibility refinement; automated verification passed.
- **Finding:** After the prior focus-restoration improvement, keyboard Tab navigation could still move out of the open mobile navigation and into page controls behind the backdrop. This undermined the drawer's modal interaction model.
- **Change:** While open, the sidebar now has an accessible dialog name and `aria-modal="true"`. A keyboard handler wraps forward Tab from the final navigation item to the first, and Shift+Tab from the first to the final item. Escape and backdrop dismissal still restore focus to the menu button. Implementation commit: `cc791dba5076c9f42290e56d35af7f8e13feca47`; regression test commit: `39eac6991bcf39562a39906d2149dc1944a60775`.
- **Verification:** Exact source/test commit `39eac6991bcf39562a39906d2149dc1944a60775` passed Frontend CI run #49 (ID `48158870746`) and Python CI run #115 (ID `48158870731`). Frontend logs confirm nine passing tests, TypeScript check and production build; Python CI completed successfully.
- **Verification boundary:** Automated tests do not replace real-browser and assistive-technology testing. The focus trap is implemented for keyboard Tab/Shift+Tab; pointer/touch behavior and screen-reader announcement quality still require visual/device acceptance.
- **Status:** PR #6 remains open/draft; P11-13 remains In Progress. No merge or deployment authorization is implied.


### HIST-20261208-020 — Lock background scrolling behind mobile navigation
- **Date:** 2026-12-08.
- **Type/status:** Responsive/accessibility refinement; automated verification passed.
- **Finding:** The mobile navigation drawer overlaid the page, but the underlying document could continue scrolling while the drawer was open.
- **Change:** Opening the drawer now preserves the body's previous inline overflow setting and applies `overflow: hidden`; closing/unmounting restores the previous value. Implementation commit: `872a49a019a408bc1dc8b9503ecb6077bff55179`; regression test commit: `c736744cd9224fac811968a46cf50e31fc9365e2`.
- **Verification:** Exact source/test commit `c736744cd9224fac811968a46cf50e31fc9365e2` passed Frontend CI run #50 (ID `48159234836`) and Python CI run #116 (ID `48159234804`). Frontend logs confirm ten passing tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** Automated jsdom coverage confirms inline overflow is set and restored. Real iOS Safari/Android Chrome scroll behavior still needs device testing; CSS/body overflow behavior can differ across mobile browser implementations.
- **Status:** PR #6 remains open/draft; P11-13 remains In Progress. No merge/deployment authorization is implied.


### HIST-20261208-021 — Remove misleading unread notification dot
- **Date:** 2026-12-08.
- **Type/status:** UI consistency correction; automated verification passed.
- **Finding:** The header notification bell displayed a persistent dot while the Notifications page stated that there were no notifications and no notification services were connected. This could falsely imply an unread alert.
- **Change:** Removed the static dot from the bell, removed its unused CSS rule, and added a regression assertion that the empty inbox does not show the indicator. Implementation commits: `0d85da39be808ae927cf0d0e432eea1af62123a9`, `84216c8e3dd04fdf4cfb2a0176525361a15d8442`, `6fde6dee0ce6c869000ad3116dfb651c17b41c4a`.
- **Verification:** Latest source commit `6fde6dee0ce6c869000ad3116dfb651c17b41c4a` passed Frontend CI run #52 (ID `48159555679`) and Python CI run #118 (ID `48159555673`). Frontend logs confirm ten passing tests, TypeScript checking and production build; Python CI completed successfully.
- **Status:** PR #6 remains open/draft; P11-13 remains In Progress. No merge or deployment authorization is implied.


### HIST-20261209-022 — Reconcile the canonical P11-13 status and handoff
- **Date:** 2026-12-09.
- **Type/status:** Documentation consistency correction.
- **Finding:** The P11-13 row in the Task Board still described an older eight-test state and cited an obsolete source commit, while later append-only history entries recorded ten passing tests and the mobile focus/scroll/notification refinements. The AI Handoff also contained contradictory current test counts (ten in one bullet, eight and seven in older bullets).
- **Change:** Replaced the canonical P11-13 Task Board row with the current scope, ten-test coverage, latest verified code/test commit and exact CI evidence. Reconciled the AI Handoff's current-state section to one current snapshot and removed stale test-count/status statements from that section. Updated the root README current-status date and clarified that the latest verified source commit is distinct from later documentation-only branch commits.
- **Evidence:** Latest verified code/test commit remains `6fde6dee0ce6c869000ad3116dfb651c17b41c4a`; Frontend CI #52 and Python CI #118 passed. Documentation-only changes are recorded on the same feature branch and do not alter the verified source code.
- **Status:** P11-13 remains In Progress. This documentation correction does not constitute visual/device acceptance, technical approval, owner acceptance, merge authorization or deployment approval.


### HIST-20261209-023 — Close mobile navigation on desktop breakpoint changes
- **Date:** 2026-12-09.
- **Type/status:** Responsive behavior correction; automated verification passed.
- **Finding:** If the mobile navigation drawer was open and the viewport widened beyond the 760px mobile breakpoint, the sidebar became the permanent desktop sidebar through CSS but React still treated it as a modal dialog. This could leave modal ARIA semantics and the body scroll lock active on desktop. Resizing back to mobile could also leave keyboard focus inside the now-hidden sidebar.
- **Change:** Added a viewport resize handler. Crossing above 760px closes the mobile drawer and allows the existing effect cleanup to restore body scrolling. Returning to mobile moves focus to the visible menu button if focus was inside the now-hidden sidebar. Added a regression test covering open-on-mobile, resize to desktop, scroll restoration, resize back to mobile and focus restoration.
- **Implementation:** App commit `6eda0a085d519ce4feef388ec0f6cf9fe529c093`; test commit `6b04fcd97237da698432d55154e6a8a26ef4b5d0`.
- **Verification:** Exact source/test commit `6b04fcd97237da698432d55154e6a8a26ef4b5d0` passed Frontend CI run #60 (ID `48160813939`) and Python CI run #126 (ID `48160813775`). Frontend logs confirm eleven passing UI tests, TypeScript check and Vite production build; Python CI completed successfully.
- **Verification boundary:** Automated resize-event behavior is covered. Real browser orientation changes, device resizing, focus rendering and assistive-technology behavior still require browser/device review.
- **Status:** P11-13 remains In Progress. No merge, owner acceptance or deployment authorization is implied.


### HIST-20261209-024 — Clarify superseded initial frontend snapshot and remaining PR gate
- **Date:** 2026-12-09.
- **Type/status:** Documentation clarity refinement.
- **Finding:** The Task Board's dated initial P11-13 implementation notes accurately recorded the early scaffold state but did not explicitly say that the section was historical and superseded. The AI Handoff's immediate-next-work list also still described lockfile generation as a PR gate even though the lockfile is committed and verified.
- **Change:** Labeled the initial implementation record as a historical snapshot superseded by the current Task Board row and later dated entries. Updated the AI Handoff's PR #6 gate to reflect the actual remaining work: real-browser/device review, required technical review and explicit owner acceptance.
- **Status:** P11-13 remains In Progress. No implementation or approval gate was changed.


### HIST-20261209-025 — Clarify that the frontend shell is not deployed
- **Date:** 2026-12-09.
- **Type/status:** Product-status wording correction; automated verification passed.
- **Finding:** The Overview banner said “The terminal interface is online” even though the frontend has not been deployed and the VPS has not been connected. Although the sentence distinguished the disconnected backend, “online” could imply that the Nexus application was already hosted and reachable.
- **Change:** Reworded the banner to say “The terminal interface shell is in place.” Updated the existing BTC empty-state regression test to assert the accurate wording and guard against implying deployment.
- **Implementation:** App commit `d0d52e9342db888b8184d62c0a09657a647d3730`; regression assertion commit `73f3ce7b97a1bdc301b3de76f8f3f7b12c508aad`.
- **Verification:** Exact source/test commit `73f3ce7b97a1bdc301b3de76f8f3f7b12c508aad` passed Frontend CI run #61 (ID `48161409910`) and Python CI run #127 (ID `48161409791`). Frontend logs confirm eleven passing UI tests, TypeScript check and Vite production build; Python CI completed successfully.
- **Status:** P11-13 remains In Progress. No deployment or owner acceptance is implied.


### HIST-20261209-026 — Remove ambiguous deployment and navigation status indicators
- **Date:** 2026-12-09.
- **Type/status:** UI truthfulness refinement; automated verification passed.
- **Finding:** The header showed a green status dot beside “INITIALISING” while Nexus was not deployed and its backend was disconnected. The Overview navigation item also carried a permanent dot without a corresponding alert or explanatory status, which could be mistaken for unread activity.
- **Change:** Replaced the header label with “NOT DEPLOYED”, retained a neutral muted status dot, removed the unused green-dot styling and removed the unexplained static Overview dot. Added regression assertions for the deployment label and absence of the Overview dot.
- **Implementation:** App commit `c7f8512dee1dd0bce2e32d63ad0d4f0d3e955b0a`; CSS commit `8f12c2e08ff63af125be42afbf1984331ee9065f`; test/source head `c7151beb1c28df6d920f5fb507fc0c885d24b808`.
- **Verification:** Frontend CI #65 (ID `48163735512`) and Python CI #131 (ID `48163735311`) passed for PR head `c7151beb1c28df6d920f5fb507fc0c885d24b808`. Frontend logs confirm `npm ci`, eleven passing UI tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** Automated assertions cover the revised status cues. This is not a real-browser/device visual review or independent accessibility review.
- **Status:** P11-13 remains In Progress. No owner acceptance, merge or deployment authorization is implied.


### HIST-20261209-027 — Improve contrast of low-priority interface labels
- **Date:** 2026-12-09.
- **Type/status:** Visual accessibility refinement; automated build/test verification passed.
- **Finding:** Source-level contrast calculation found that the footer and sidebar version microcopy used foreground colors with approximately 3.27:1 contrast against the base terminal background. This is below the WCAG 2.1 AA 4.5:1 target for normal-sized text.
- **Change:** Raised both text colors from muted blue-gray values to `#71808e`, producing approximately 4.81:1 contrast against the base `#090d12` background. Other interface colors were not globally changed.
- **Implementation:** CSS commit `6520ec7b4bdd4a090907d873967f5afa2a2d7f90`.
- **Verification:** Frontend CI #67 (ID `48164206367`) and Python CI #133 (ID `48164206354`) passed for PR head `6520ec7b4bdd4a090907d873967f5afa2a2d7f90`. Frontend logs confirm `npm ci`, eleven passing UI tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** The contrast calculation applies to the base background; this was a targeted two-label correction, not a complete palette audit or rendered browser/device review. Other text/background combinations still need systematic contrast verification.
- **Status:** P11-13 remains In Progress. No owner acceptance, merge or deployment authorization is implied.


### HIST-20261209-028 — Cover mobile drawer header transitions
- **Date:** 2026-12-09.
- **Type/status:** Frontend regression-test expansion; automated verification passed.
- **Finding:** The existing mobile drawer tests covered backdrop and Escape dismissal, but did not directly assert the persistent menu button's close path or the interaction where the persistent header Notifications control is used while the drawer is open.
- **Change:** Added two regression tests. The first verifies that the menu close control closes the dialog and restores the body's pre-existing inline overflow value. The second verifies that opening Notifications from the header closes the drawer, releases the scroll lock, and displays the Notifications page.
- **Implementation:** Test commit `843fac1b7367f3d4ea5b22f7cba0e7bd306d1fe5`.
- **Verification:** [Frontend CI #69](https://github.com/UBMPC/nexus/actions/runs/48165902564) and [Python CI #135](https://github.com/UBMPC/nexus/actions/runs/48165902622) passed for exact commit `843fac1b7367f3d4ea5b22f7cba0e7bd306d1fe5`. Frontend logs confirm thirteen passing UI tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** These are automated jsdom interaction tests, not real-browser visual or mobile-device testing. P11-13 remains In Progress; technical review and explicit owner acceptance remain pending.


### HIST-20261209-029 — Correct page landmark semantics
- **Date:** 2026-12-09.
- **Type/status:** Frontend accessibility refinement; automated verification passed.
- **Finding:** Source review found that the top bar, page content and footer were all nested inside a single `main` landmark. This obscured the expected separate banner, main-content and content-information landmarks for assistive technology.
- **Change:** Converted the outer layout wrapper to a neutral `div`, retained the top bar as the page `header` (banner landmark), made the page content the sole `main` landmark, and retained the footer as the content-information landmark. Added a regression test asserting all three landmarks and the main-content target.
- **Implementation:** App change `dee8fe062c32c9618c7211049d6fb7c98d3a375e`; test/head commit `f74eab468b138f6708248b54ce28ef3cfdbbb838`.
- **Verification:** [Frontend CI #71](https://github.com/UBMPC/nexus/actions/runs/48166296941) and [Python CI #137](https://github.com/UBMPC/nexus/actions/runs/48166297085) passed for exact source/test head `f74eab468b138f6708248b54ce28ef3cfdbbb838`. Frontend logs confirm fourteen passing UI tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** Landmark assertions are automated DOM/accessibility-role tests. Screen-reader behavior still needs real browser and assistive-technology review. P11-13 remains In Progress; no owner acceptance, merge or deployment authorization is implied.

### HIST-20261209-030 — Complete mobile modal focus scope, page titles and small-text contrast
- **Date:** 2026-12-09.
- **Type/status:** Frontend accessibility and visual-contrast refinement; automated verification passed.
- **Findings:** The mobile navigation was labelled as a modal, but the focus trap covered only the nine section buttons and had no close control inside the dialog. Keyboard focus could therefore escape through the persistent header control. The browser tab title also remained static when navigating between sections. A further contrast check found two small-text combinations below the 4.5:1 WCAG AA normal-text target.
- **Changes:** Added a dedicated close button inside the mobile navigation dialog; expanded focus containment to all drawer buttons and redirects focus back into the dialog if focus enters from an outside control; updated the browser document title for the active section or Notifications page; added regression coverage for these interactions; raised BTC helper text and placeholder metadata colors to `#7b8998`.
- **Implementation:** App commits `a16801926999bce46742374dbe0d6c2e5359352a`, `7e674b0ab3b63a5e09ee15f0514bd9f904a3b61f` and `3ff33f8e41bb285f16240502be9eda9769a7d94c`; CSS commits `42dd70b5220fca9325354e5301284e86b91bcfae` and `fec69779bca2a2c19d7f10f3705903a598375c32`; regression-test head `89767b77eb31a7fea7cc28aea570ced807cff2b2`.
- **Verification:** Sixteen UI tests passed, including focus containment with the header menu button focused outside the dialog. Frontend CI #77 (ID `48167955277`) passed for test commit `89767b77eb31a7fea7cc28aea570ced807cff2b2`. Latest CSS commit `fec69779bca2a2c19d7f10f3705903a598375c32` passed [Frontend CI #78](https://github.com/UBMPC/nexus/actions/runs/48168047811) and [Python CI #144](https://github.com/UBMPC/nexus/actions/runs/48168047883). Frontend logs confirm all sixteen tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Contrast evidence:** Targeted calculations: footer/version `#71808e` on base `#090d12` approximately 4.81:1; BTC helper `#7b8998` on panel `#111a23` approximately 4.91:1; placeholder metadata `#7b8998` on panel `#101720` above 5:1. These are targeted source-color calculations, not a complete rendered-state contrast audit.
- **Verification boundary:** Vitest/jsdom checks do not establish actual browser focus behavior, screen-reader announcements, touch ergonomics or rendered responsive layout. P11-13 remains In Progress; technical review and owner acceptance remain pending.

### HIST-20261209-031 — Remove decorative glyphs from accessible control names
- **Date:** 2026-12-09.
- **Type/status:** Frontend accessibility refinement; automated verification passed.
- **Finding:** Navigation buttons included decorative Unicode icon glyphs in their accessible names. This made names less predictable for screen-reader users and forced tests to match labels that included visual symbols.
- **Change:** Marked decorative navigation, quick-action, BTC, banner and placeholder glyphs as hidden from assistive technology. Navigation controls now expose their text labels without decorative symbols. Added a regression test for exact accessible names.
- **Implementation:** App commit `6216b07181954a001f5d26eb81bbff09e72f34d5`; test/head commit `6d082f5ea8a999fcfebe3efe96e641093251f2cb`.
- **Verification:** [Frontend CI #80](https://github.com/UBMPC/nexus/actions/runs/48168532513) and [Python CI #146](https://github.com/UBMPC/nexus/actions/runs/48168532393) passed for exact commit `6d082f5ea8a999fcfebe3efe96e641093251f2cb`. Frontend logs confirm seventeen passing UI tests, TypeScript checking and Vite production build; Python CI completed successfully.
- **Verification boundary:** Accessible-name assertions are automated DOM tests; screen-reader pronunciation/announcement still requires real browser and assistive-technology review. P11-13 remains In Progress.

### HIST-20261209-032 — Publish consolidated frontend accessibility and responsive review
- **Date:** 2026-12-09.
- **Type/status:** Documentation consolidation / source-level review snapshot published.
- **Change:** Added `docs/FRONTEND_ACCESSIBILITY_AUDIT.md` to consolidate semantic landmarks, accessible names, mobile modal behavior, responsive source breakpoints, targeted text-contrast calculations, automated verification and the remaining real-browser/device acceptance checklist.
- **Verification boundary:** The document explicitly distinguishes source-level and jsdom evidence from rendered browser/device testing. It does not claim full WCAG conformance or owner acceptance.
- **Implementation:** Documentation commit `740083d0b5eedad59faaed42a770b52bc0899d20`; linked from the documentation index, README, Task Board and AI Handoff.
- **Status:** P11-13 remains In Progress; real-browser/device and assistive-technology review, independent technical review and explicit owner acceptance remain pending.


### HIST-20261209-033 — Isolate the mobile navigation modal from background assistive-technology content
- **Date:** 2026-12-09.
- **Type/status:** P11-13 accessibility refinement / Implemented and CI verified.
- **Finding:** The mobile navigation declared modal-dialog semantics and trapped keyboard focus, but the application header/content and skip link remained exposed to assistive technology outside the dialog. The backdrop was also still a semantic, keyboard-focusable button despite serving only as a pointer dismissal surface.
- **Change:** While the mobile drawer is open, the main application area and skip link are hidden from the accessibility tree; the skip link is removed from keyboard order. The backdrop is hidden from assistive technology and removed from keyboard order while retaining pointer dismissal. The in-dialog close control remains the accessible dismissal route; header controls become available again after the dialog closes.
- **Test correction:** Updated the seventeen-test suite to assert background/skip-link isolation, backdrop exclusion and the expected sequence of closing the dialog before using header controls. Initial test runs #85 and #86 failed because older tests still queried header controls after those controls were intentionally hidden; this was a test-expectation mismatch, not a production type/build failure. The corrected suite passed.
- **Implementation:** App commits `3d95549ce9bbea3872674a48163f9345e576f692` and `036d53781d34d584d95e1aa6aa41ee30f0ee1756`; test commits `4e9fc8878bae4dd101840bf3751d840515a4b3a1` and final test/head commit `cd3413fb76730554a44c203e5afd30f8215cceb8`.
- **Verification:** [Frontend CI #87](https://github.com/UBMPC/nexus/actions/runs/48219073418) and [Python CI #153](https://github.com/UBMPC/nexus/actions/runs/48219073399) passed for exact PR head `cd3413fb76730554a44c203e5afd30f8215cceb8). Frontend CI completed locked dependency installation, all seventeen UI tests, TypeScript checking and the Vite production build; Python CI completed successfully.
- **Verification boundary:** This is automated DOM-level evidence, not a real screen-reader/browser/device test. Rendered responsive behavior, touch, browser zoom, full contrast states, independent technical review and explicit owner acceptance remain outstanding. P11-13 remains In Progress; PR #6 remains draft.


### HIST-20261209-034 — Add real Chromium responsive and keyboard checks; investigate focus indicator
- **Date:** 2026-12-09.
- **Type/status:** P11-13 browser-verification infrastructure / Implemented; latest browser confirmation pending.
- **Change:** Added `frontend/scripts/responsive-browser-check.mjs` and integrated a pinned Playwright 1.56.1 + Chromium run into the existing frontend pull-request workflow. The script checks horizontal overflow at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px; mobile dialog/background/skip-link isolation; focus cycling; scroll lock/restoration; drawer/header separation; short-height mobile and desktop sidebar-footer reachability; and visible keyboard focus.
- **Scope:** This is automated real Chromium coverage on GitHub Actions, not a substitute for manual browser/device, screen-reader, touch, browser zoom or rendered-contrast review.
- **Finding:** Initial Chromium runs #1, #90, #91 and #92 reached the keyboard-focus assertion after the viewport, mobile modal, scroll and footer checks. The assertion showed that the focused element matched `:focus-visible` but Chromium computed a zero-width outline. This is a genuine focus-indicator defect, not merely a test expectation mismatch.
- **Correction under verification:** Revised the CSS focus rule in commits `f01f1744da1ae797bb1e8e96ccf32194af6221dc` and `4f59856d715054e5cdc2897493e38581a0aa53bc`; expanded the browser diagnostic in `21e8ba59ba9bd77c6e26bffd80fd14937db8607c`. The latest PR-head Frontend CI #95 passed all seventeen Vitest tests, TypeScript checking and production build; its Chromium stage is still running. Python CI #161 is running.
- **Earlier browser evidence:** The first Chromium run confirmed the configured viewport checks, mobile modal isolation/focus cycle, scroll locking and short-height drawer/footer checks before failing at the focus-outline assertion. Later runs reproduced the zero-width outline despite initial CSS changes; do not mark the focus defect resolved until the latest diagnostic/browser run confirms it.
- **Governance:** P11-13 remains In Progress; PR #6 remains draft/unmerged. Real-device assistive-technology review, browser zoom, rendered contrast review, independent technical review and owner acceptance remain outstanding.


### HIST-20261209-035 — Correct browser-verification status after focus-outline failure
- **Date:** 2026-12-09.
- **Type/status:** Verification correction / In Progress.
- **Correction:** HIST-034 and the first documentation update described Frontend CI #95 as still running. It subsequently completed with failure at the Chromium keyboard-focus assertion. The seventeen Vitest tests, TypeScript check and Vite production build had passed; the browser assertion found `focusVisible: true` while computed `outlineWidth` remained `0px`.
- **Evidence:** [Frontend CI #95](https://github.com/UBMPC/nexus/actions/runs/48220434120). The Chromium diagnostic confirmed the focus CSS rule was present in the loaded stylesheet and matched, but computed outline width remained zero. CSS specificity/important declarations were strengthened; a further diagnostic now records all matched rules and inline style. [Frontend CI #98](https://github.com/UBMPC/nexus/actions/runs/48220757915) is the current verification run.
- **Status:** Do not mark the focus indicator resolved until Chromium produces a non-zero visible indicator and the complete browser job passes. P11-13 remains In Progress; PR #6 remains draft/unmerged.


### HIST-20261209-036 — Remove the focus-outline transition delay
- **Date:** 2026-12-09.
- **Type/status:** Chromium finding root cause and corrective implementation / CI verification pending.
- **Root cause:** The real-browser diagnostic showed the matching `:focus-visible` rule was loaded and matched the focused quick-action button, but computed outline width remained zero immediately after keyboard focus. The quick-action card uses a blanket `transition: 0.18s`, which also transitioned the outline from its initial zero width; the browser assertion sampled before the 180ms transition completed.
- **Correction:** The shared focus-visible rule now applies `transition: none !important` alongside a 2px solid outline, so keyboard focus indicators appear immediately rather than being delayed by component hover transitions.
- **Regression check:** The Chromium script now also asserts the focused element has a 2px outline and a computed transition duration of `0s`.
- **Implementation:** CSS commit `4ffe9bcc74a7b7f7a16bc3c0b56a3b8d1d522f20`; browser-test commit `ebb5f4676b997b1eabe7f687f4fa39abeb1601db`.
- **Verification:** Latest source commit's Frontend CI #100 passed the seventeen Vitest tests, TypeScript check and production build; Chromium installation/browser stage is still running. Python CI #166 is running. Do not call the focus correction verified until Chromium completes successfully.
- **Status:** P11-13 remains In Progress; PR #6 remains draft/unmerged.


### HIST-20261209-037 — Chromium responsive and keyboard checks pass
- **Date:** 2026-12-09.
- **Type/status:** P11-13 real-browser automation / Passed.
- **Verification:** [Frontend CI #100](https://github.com/UBMPC/nexus/actions/runs/48221038663) passed for source/test commit `ebb5f4676b997b1eabe7f687f4fa39abeb1601db`; [Python CI #166](https://github.com/UBMPC/nexus/actions/runs/48221038619) also passed.
- **Chromium results:** No horizontal overflow at 320, 360, 390, 414, 760, 761, 1024, 1280 and 1440 CSS px; main-area bounds stayed within the viewport; mobile modal background/skip-link/backdrop isolation passed; keyboard focus cycled within the drawer; body scroll locked/restored; drawer remained below the 62px header; mobile and desktop sidebar footers remained reachable at short height; keyboard focus-visible rendered a 2px outline with zero transition duration.
- **Root cause/fix:** The quick-action cards used `transition: 0.18s`, delaying the focus outline. Focus-visible controls now set `transition: none !important`; the browser test checks both the outline width and transition duration.
- **Verification boundary:** These are automated Chromium checks on GitHub Actions, not manual screen-reader, real-device touch, browser zoom or full rendered-contrast acceptance. Those checks, independent technical review and explicit owner acceptance remain pending. P11-13 remains In Progress; PR #6 remains draft.


### HIST-20261209-038 — Reconcile P11-13 evidence and separate automated checks from real-world acceptance
- **Date:** 2026-12-09.
- **Type/status:** Documentation reconciliation, expanded test coverage and verification correction / In Progress.
- **Owner request:** Keep the repository's README and supporting project records current with what has been completed, what has been tested, and what still requires real-world/manual testing.
- **Completed baseline evidence:** Frontend CI #100 and Python CI #166 passed for the prior verified browser-test commit `ebb5f4676b997b1eabe7f687f4fa39abeb1601db`. Chromium verified no horizontal overflow at nine CSS widths (320, 360, 390, 414, 760, 761, 1024, 1280 and 1440), mobile modal isolation, focus cycling, scroll lock/restoration, drawer/header separation, short-height sidebar/footer reachability and an immediate 2px keyboard focus outline.
- **Expanded automated coverage:** Added 640px and 320px CSS reflow-width checks, representing 200% and 400% layout widths from a 1280px reference viewport, plus computed contrast samples for the sidebar version, WIP placeholder footer, active navigation and Notifications empty-state label. These checks do not operate browser zoom UI and do not constitute a comprehensive rendered-state WCAG audit.
- **Verification correction:** Frontend CI #106 failed in the newly expanded test harness because it queried `.placeholder-foot` while the Overview page was displayed. The run log confirmed the keyboard focus outline itself passed (2px, zero transition duration). The script was corrected to navigate to Settings before sampling placeholder text. A subsequent cleanup removed a quick-card selector that was not present after navigation. [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and Python CI #174 were pending when this entry was written; do not mark expanded checks passed until the latest PR-head CI completes successfully.
- **Manual testing still required:** Browser zoom UI at 200%/400%; text resizing/reflow; manual visual review at desktop/tablet/mobile and short heights; desktop and mobile screen-reader testing; real-device touch target/gesture testing; comprehensive rendered contrast across gradients, transparency and interactive/status states; cross-browser checks including iOS Safari and Android where available.
- **Governance:** Independent technical review and explicit owner acceptance remain pending. P11-13 remains In Progress; PR #6 remains draft and unmerged. No VPS access, DNS setup or deployment is authorized by this work.
- **Documentation updated:** Repository README, Task Board, AI Handoff and Frontend Accessibility and Responsive Review now distinguish baseline automated evidence, expanded checks awaiting CI, and manual real-world acceptance.


### HIST-20261209-039 — Expanded reflow and targeted contrast automation passes
- **Date:** 2026-12-09.
- **Type/status:** Verification result / Passed.
- **Evidence:** [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and [Python CI #174](https://github.com/UBMPC/nexus/actions/runs/48222524951) both passed on corrected browser-test commit `c02eafa980296b1c39fc36adf69c93fcfc934643`.
- **Coverage added and passed:** Chromium viewport/reflow checks at 640px and 320px CSS widths, equivalent to 200% and 400% layout widths from a 1280px reference viewport; computed contrast samples for the sidebar version, WIP placeholder footer, active navigation and Notifications empty-state label. Existing responsive, modal, keyboard, focus-outline and scroll checks also remained green.
- **Correction context:** The earlier Frontend CI #106 failure was a test-harness selector issue: the script queried the WIP placeholder footer while the Overview page was open. The script now navigates to Settings before sampling it. The failed run's diagnostic confirmed the keyboard focus outline was 2px with zero transition duration.
- **Verification boundary:** These reflow widths do not operate the browser's zoom UI. Targeted computed-color samples are not a comprehensive rendered WCAG audit. Manual browser zoom/text resize, visual cross-device review, desktop/mobile screen-reader testing, physical-device touch testing and comprehensive rendered contrast review remain outstanding.
- **Governance:** P11-13 remains In Progress; PR #6 remains draft and unmerged. Independent technical review and explicit owner acceptance remain pending. No VPS access, DNS setup or deployment is authorized.
- **Documentation:** README, Task Board, AI Handoff and Frontend Accessibility and Responsive Review were reconciled to record the successful run and remaining manual acceptance work.


### HIST-20261209-040 — Latest P11-13 documentation commit passes both CI workflows
- **Date:** 2026-12-09.
- **Type/status:** Documentation-head validation / Passed.
- **Commit tested:** `da888be31ab92357a5b1b9e4d36186e032a1dbca`.
- **Evidence:** [Frontend CI #120](https://github.com/UBMPC/nexus/actions/runs/48222854405) and [Python CI #186](https://github.com/UBMPC/nexus/actions/runs/48222855179) both completed successfully.
- **Scope:** These runs validate the latest documentation-bearing PR head and show that the docs changes did not break either workflow. They are not new functional frontend/browser tests and do not supersede the expanded Chromium evidence in HIST-039.
- **Current status:** PR #6 remains open and draft. P11-13 remains In Progress. Manual browser zoom/text reflow, visual cross-device review, desktop/mobile screen-reader testing, real-device touch review, comprehensive rendered contrast audit, independent technical review and explicit owner acceptance remain outstanding. No VPS connection, DNS setup, merge or deployment was authorized.
- **Documentation:** README, Task Board and AI Handoff updated with the latest CI evidence; this history entry records the result chronologically.


### HIST-20261209-041 — Explain transient GitHub Actions failure notifications
- **Date:** 2026-12-09.
- **Type/status:** CI investigation / Resolved on latest branch head.
- **Owner concern:** GitHub sent repeated "run failed" emails while P11-13 frontend work was progressing.
- **Finding:** Recent failures were all in the Frontend workflow's automated Chromium responsive/keyboard-check step, not Python CI and not a deployed/production service. The inspected Frontend CI #107 log shows the keyboard focus diagnostic itself passed (visible 2px outline, correct accent color, zero transition delay); the run then failed because a contrast-sampling test queried a quick-card description that was not present in the current page state. This was a test-harness/page-state selector issue, not evidence that the app's backend or live trading functions failed.
- **Other failed attempts:** Frontend runs #104–#107 failed during rapid iteration on the new browser-check script. The test selector/page-state assumptions were corrected in subsequent commits. GitHub may email for each failed historical run even after a later commit fixes the test.
- **Current verified result:** Expanded functional browser checks passed in Frontend CI #108 and Python CI #174 on source/test commit `c02eafa980296b1c39fc36adf69c93fcfc934643`. Latest documentation-head commit `4ba0f567311b81c5ad4b47476c68702d9553fff7` passed Frontend CI #121 and Python CI #187. The latest branch head is green; older failure emails refer to earlier commits.
- **Links:** [Frontend CI #107 failure](https://github.com/UBMPC/nexus/actions/runs/48222476403), [Frontend CI #108 pass](https://github.com/UBMPC/nexus/actions/runs/48222524715), [Python CI #174 pass](https://github.com/UBMPC/nexus/actions/runs/48222524951), [Frontend CI #121 pass](https://github.com/UBMPC/nexus/actions/runs/48223929373), [Python CI #187 pass](https://github.com/UBMPC/nexus/actions/runs/48223929398).
- **Status/limitations:** This resolves the specific recent CI failures; it does not mean manual accessibility/device acceptance is complete. PR #6 remains draft and unmerged.
- **Documentation:** AI Handoff and Task Board now explain how to distinguish historical failed runs from the current branch-head status.


### HIST-20261209-042 — Latest PR head passes CI; manual acceptance guide prepared
- **Date:** 2026-12-09.
- **Type/status:** Automated verification / Passed; manual acceptance preparation / Documented.
- **Tested commit:** `5fb6f53ec148abe26465d9fb2b04b8cab3df3c57`.
- **Evidence:** Frontend CI #122 passed ([run](https://github.com/UBMPC/nexus/actions/runs/48327355457)); Python CI #188 passed ([run](https://github.com/UBMPC/nexus/actions/runs/48327355080)).
- **Frontend coverage:** Seventeen UI tests, TypeScript check, Vite production build and Chromium responsive/keyboard/reflow/targeted computed-contrast checks completed successfully.
- **Manual acceptance preparation:** Added [FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md), a repeatable checklist and evidence template covering actual browser zoom/text resizing, visual/responsive review, keyboard-only operation, desktop/mobile screen readers, physical touch devices, rendered contrast and cross-browser checks.
- **Limitations:** The guide has not been executed. No physical-device, screen-reader, browser zoom UI or comprehensive rendered-state contrast acceptance is claimed. Independent technical review and explicit owner acceptance remain outstanding.
- **Governance:** PR #6 remains open/draft/unmerged. No VPS access, DNS, deployment or merge authorization is implied.


### HIST-20261209-043 — Latest PR head passes complete frontend and Python CI
- **Date:** 2026-12-09.
- **Type/status:** Automated verification / Passed.
- **Tested commit:** `4762be3f7db2cabc151df260ced185a3e7467f27` (current PR #6 head at verification).
- **Evidence:** [Frontend CI #123](https://github.com/UBMPC/nexus/actions/runs/48327842500) and [Python CI #189](https://github.com/UBMPC/nexus/actions/runs/48327842360) both completed successfully.
- **Frontend workflow:** Locked dependency install, all seventeen UI tests, TypeScript check, Vite production build, pinned Playwright installation, Chromium installation and the real-browser responsive/keyboard checks all passed.
- **Python workflow:** Dependency-lock verification, locked dependency installation, Ruff lint, Ruff format, strict type checking, environment smoke tests and dependency vulnerability audit all passed.
- **Acceptance boundary:** These are automated checks only. Browser zoom UI, manual visual review, screen readers, real-device touch, comprehensive rendered-state contrast and cross-browser acceptance remain outstanding. Independent technical review and explicit owner acceptance also remain outstanding.
- **Current direction:** Owner has asked to accelerate toward connecting the Contabo VPS and seeing the Nexus interface. Prepare a narrowly scoped, frontend-only staging plan after the remaining review/acceptance gates; do not expose or deploy an unreviewed branch, configure DNS, or treat this direction as authorization for backend implementation, production deployment or merge.
- **Governance:** PR #6 remains open/draft/unmerged. P11-06 remains separately gated. No VPS credentials, private infrastructure identifiers or secrets are recorded here.


### HIST-20261209-044 — Owner prioritizes a visible Nexus preview; private VPS plan prepared
- **Date:** 2026-12-09.
- **Type/status:** Owner direction / Recorded; staging plan / Prepared, not executed.
- **Owner direction:** Accelerate development so the project can move to connecting the Contabo VPS and the owner can see the Nexus interface in a browser.
- **Plan selected for preparation:** A minimal static frontend preview served only on the VPS loopback interface and viewed through an SSH local port-forward. This avoids exposing an unfinished frontend publicly or creating DNS prematurely. The preview is isolated from backend, database, live feeds, authentication and trading.
- **Plan document:** [FRONTEND_VPS_PREVIEW_PLAN.md](FRONTEND_VPS_PREVIEW_PLAN.md).
- **Current state:** No SSH session has been opened; no server command, hardening, package installation, file deployment, firewall change, DNS change or application deployment has occurred.
- **Next dependency:** Owner establishes the initial SSH session through an SSH client using credentials held locally. Passwords must not be shared in chat or committed to GitHub. Once connected, perform baseline inspection and hardening before installing the static preview.
- **Governance:** This owner direction authorizes preparation to connect, not production deployment, backend implementation, P11-06, PR merge or acceptance of P11-13. PR #6 remains draft/unmerged.


### HIST-20261209-042 — Reconciled live PR #6 head and CI evidence
- **Type/status:** Repository verification / Verified.
- **Finding:** The handoff and README contained an older PR #6 head/CI snapshot. A live pull-request fetch showed the current head is `0ed91abb2481c4cfd57e07f722cb8b1eaa021ece`.
- **Verification:** The current head passed [Frontend CI #125](https://github.com/UBMPC/nexus/actions/runs/48330159053) and [Python CI #191](https://github.com/UBMPC/nexus/actions/runs/48330159263). Both workflows completed successfully.
- **Documentation:** README, Task Board and AI Handoff now point to the current head and run evidence.
- **Boundary:** PR #6 remains open and draft. Automated CI does not replace manual browser/device acceptance, independent review or owner acceptance. No merge, production deployment, DNS or VPS changes occurred.
- **Related:** [PR #6](https://github.com/UBMPC/nexus/pull/6), [FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md), [FRONTEND_VPS_PREVIEW_PLAN.md](FRONTEND_VPS_PREVIEW_PLAN.md).



### HIST-20261209-045 — Initial Contabo SSH access established and host identity checked
- **Date:** 2026-12-09.
- **Type/status:** Infrastructure access milestone / Established.
- **Client:** Tabby on the owner's M2 Mac; Tabby is the intended ongoing SSH client. Termius is not required.
- **Verification path:** Tabby identified the presented host key as ECDSA (`ecdsa-sha2-nistp256`). The owner independently accessed the Ubuntu VPS through Contabo VNC and ran `ssh-keygen -lf /etc/ssh/ssh_host_ecdsa_key.pub -E sha256`. The resulting ECDSA fingerprint was compared with Tabby's displayed fingerprint; the owner then selected **Accept and Remember**. Tabby subsequently showed a green connected status.
- **Outcome:** Initial SSH access is established and the ECDSA host key has been accepted after out-of-band comparison. VNC was used only for this verification; Tabby is the normal management client.
- **Next step:** Run the prepared read-only baseline inspection (OS, identity, resources, storage, listening ports, firewall and installed runtime tools). Review results before making any changes.
- **Not done:** No package installation or upgrade, server hardening, account/SSH policy change, firewall modification, DNS change, frontend deployment or production deployment has occurred.
- **Governance:** This milestone enables inspection only. Any server changes will be planned from the observed baseline and documented before execution. Public project records must not contain passwords, private keys or sensitive infrastructure details.


### HIST-20261209-046 — Read-only Contabo VPS baseline captured
- **Date:** 2026-12-09.
- **Type/status:** Infrastructure inspection / Observed; no configuration changed.
- **OS:** Ubuntu 24.04.5 LTS, x86-64, kernel 6.8.0-155-generic.
- **Resources:** 11 GiB RAM; no swap; root filesystem 96 GiB total with 94 GiB available; boot and EFI partitions present; load average 0.00 at inspection.
- **Installed tools:** Python 3.12.3, Git 2.43.0; Docker absent.
- **Listeners:** Captured output showed systemd-resolved DNS sockets on loopback and SSH TCP 22 listening on all IPv4 and IPv6 interfaces.
- **Firewall:** UFW inactive.
- **Assessment:** Server appears minimally used. SSH is exposed on all interfaces and host firewall is inactive, so hardening is required before deploying the preview. This observation alone does not indicate compromise.
- **Next:** Read-only review of effective SSH authentication settings, available package updates, time synchronization, unattended-upgrades, fail2ban and network routes/addresses. Plan firewall and SSH changes only after confirming the existing access path and a recovery method.
- **No changes:** No packages installed/upgraded, no firewall/SSH/account changes, no DNS and no deployment.


### HIST-20261210-001 — Public frontend-only staging deployed and HTTPS verified
- **Date:** 2026-12-10.
- **Type/status:** Owner-directed staging deployment / Deployed and verified.
- **Owner direction:** Make the Nexus interface directly accessible at `https://nexus.ubmpc.com`; the owner does not want a local Mac preview or SSH port-forward workflow.
- **Deployment:** Spaceship DNS host `nexus` points to the Contabo VPS. Nginx serves the Vite production build from `/opt/nexus/frontend/dist`. Certbot installed a Let's Encrypt certificate and configured HTTPS.
- **Build evidence:** `npm ci` completed and `npm run build` passed on the VPS. The build output contains `index.html`, the JavaScript bundle and CSS bundle.
- **Verification evidence:** HTTPS homepage returned HTTP 200; JavaScript asset returned HTTP 200; CSS asset returned HTTP 200; `certbot renew --dry-run` succeeded; `systemctl is-active nginx` returned `active`.
- **Result:** Public frontend-only staging is available at [https://nexus.ubmpc.com](https://nexus.ubmpc.com).
- **Boundaries:** This is not production. No backend/API, live BTC market feed, signals, database, paper trading or live trading is connected. This does not merge PR #6, authorize P11-06/backend implementation, complete P11-13 manual acceptance or constitute owner acceptance of the frontend.
- **Next:** Confirm the rendered dashboard in the owner's browser; retain a repeatable, reviewed-branch build/redeploy workflow; continue the separately governed frontend review and implementation work.
- **Detailed record:** [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md).


### HIST-20261210-002 — Owner approves CI-gated automatic frontend staging deployment
- **Date:** 2026-12-10.
- **Type/status:** Owner authorization and deployment automation preparation / Workflow committed; one-time setup pending.
- **Owner decision:** Owner agreed to automate frontend publication so routine frontend commits do not require manual Tabby deployment.
- **Implementation:** Updated `.github/workflows/frontend.yml` on `feat/p11-13-frontend-shell`. A push affecting `frontend/**` on that branch runs the existing locked install, UI tests, TypeScript check, production build and Playwright/Chromium browser checks. Only after all checks pass, and only after `NEXUS_STAGING_DEPLOY_ENABLED=true`, does the workflow rsync the static build to the existing Nginx document root and verify the HTTPS endpoint.
- **Security design:** Dedicated unprivileged `nexus-deploy` account; SSH key stored as a GitHub Actions secret; pinned ECDSA host key stored as a repository variable; strict host-key checking; deployment account receives no sudo. No root SSH credential is used.
- **Trigger boundaries:** Pull-request events, `main` pushes and documentation-only changes do not deploy. Concurrency prevents an older in-progress branch run from deploying after a newer one.
- **Commits:** Workflow initially added at `dea324c4f345d1cd38ba979a6538829bb7016951` and refined for isolated deploy credentials at `2f2e3b421cd5aea0b8e70fdb5d829dd0b91e0ec9`; deployment runbook `d93aff23b98a38dd4bc84b22d32899c79f3d72e1` (later security clarification at `d2cbede01ebac30c7db307fcfd676c23b6fca309`); subsequent README/task/approval/open-question records follow on the same branch.
- **Pending:** Owner must complete the one-time VPS setup in [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md), verify the host fingerprint, add the repository secret/variables and enable the workflow. The first automated deployment has not yet been tested. Until then, current staging continues serving the already deployed build and the manual Tabby recovery procedure remains available.
- **Governance:** Owner authorization is limited to the existing public frontend-only staging preview. It does not merge or accept PR #6, authorize backend work, bypass the three-AI/implementation gates, or authorize production deployment.


### HIST-20261210-003 — MOBE order: Hyperliquid BTC-USDC authoritative; Binance BTCUSDC fallback-only
- **Date:** 2026-12-10.
- **Type/status:** Explicit owner MOBE order; source hierarchy approved and recorded. No adapter implementation or live feed verification is claimed by this documentation entry.
- **Owner instruction:** The owner clarified that their primary trading instrument is Hyperliquid BTC-USDC and ordered Nexus to prioritize Hyperliquid. Binance data must use the separate BTCUSDC perpetual instrument, not BTCUSDT, and only serve as fallback during Hyperliquid data problems.
- **Binding source policy:** Hyperliquid BTC-USDC is the authoritative primary source for BTC candles, price action, market context and all Nexus trading signals while healthy. Binance USDⓈ-M BTCUSDC perpetual is a fallback-only source when Hyperliquid data is stale, unavailable or invalid. Binance must not influence signals while Hyperliquid is healthy.
- **Failover requirements:** Label the active source and failover state; never silently blend venue data; never substitute BTCUSDT; validate recovered Hyperliquid data before failback. Verify exact native market identifiers and contract/quote conventions when implementing adapters.
- **MOBE scope:** Unanimous ChatGPT/Claude/Gemini review is bypassed for this exact source-hierarchy order. Existing Phase 1.1 scope, task dependencies and safeguards remain; this does not authorize live order execution, production deployment or unrelated work.
- **Implementation status:** Documentation/architecture decision only. No market-data adapter, feed, signal calculation or failover code has been implemented or verified as part of this order.


### HIST-20261210-004 — MOBE master order: build the complete operational BTC intelligence system
- **Date:** 2026-12-10.
- **Type/status:** Explicit owner master order (MOBE); end-to-end BTC system build authorized.
- **Owner instruction:** After issuing MOBE, the owner directed: “now start working. and dont stop on small milestones, directly stop at when we have proper working nexus BTC system.” This is a continuation and expansion of the MOBE authority already exercised for the BTC market-data source hierarchy.
- **Authorization:** Proceed with the complete initial BTC trading-intelligence system, including backend foundation, configuration, validated market-data ingestion, persistence, analysis/indicators, market-structure/regime detection, signal lifecycle and invalidation, independent risk veto, authenticated/versioned API, frontend integration, monitoring/health, tests and staging deployment needed to demonstrate an operational system. Do not pause for routine milestone approvals or unanimous ChatGPT/Claude/Gemini review within this BTC-system scope.
- **Binding data policy:** Hyperliquid BTC-USDC is authoritative for primary BTC market data and signals while healthy. Binance BTCUSDC (matching spot/perpetual market type to be confirmed) is fallback-only for Hyperliquid stale/unavailable/invalid data. Never substitute BTCUSDT, silently blend venues, or conceal failover. Validate Hyperliquid recovery before failback.
- **Boundaries retained:** No live exchange order execution, no production trading, no fabricated or unverified market data, no secrets in GitHub, no extra provider or paid service, no unrelated asset-class implementation, and no unrelated scope expansion. Keep Nexus portable and provider-neutral. Preserve the independent risk veto and stale-data/clock suppression rules.
- **Working method:** Build in coherent end-to-end slices and continue across routine milestones. Update the Task Board, technical/architecture records and handoff as substantive implementation and test evidence changes. Stop only when the BTC system is genuinely operational in the approved staging environment, or when a real external dependency/owner-only action blocks further work; report that blocker clearly rather than claiming completion.
- **Branch:** `feat/btc-intelligence-core`, created from the current frontend/documentation branch. PR #6 remains separate and unmerged.
- **Implementation status at order entry:** No backend application package or operational market-data/signal engine existed yet; the frontend shell and Python toolchain were present. This entry authorizes the work; it is not evidence of implementation or verification.


### HIST-20261210-005 — Correction: BTCUSDC market type must be confirmed before adapter activation
- **Date:** 2026-12-10.
- **Type/status:** Instrument-identity clarification / awaiting owner answer.
- **Finding:** The owner specified Hyperliquid BTCUSDC and a separate Binance BTCUSDC fallback feed, but did not explicitly state spot versus perpetual. The initial implementation provisionally assumed Hyperliquid perpetual coin `BTC` and Binance USD-M futures `BTCUSDC`. The owner subsequently confirmed this is the correct market type in HIST-20261210-009; the former uncertainty is resolved.
- **Official API distinction:** Hyperliquid's developer documentation distinguishes perpetual markets (coin identifiers from perpetual metadata) from spot markets; the app's BTC/USDC spot pair maps to `UBTC/USDC` in the spot universe. The adapter must resolve the actual spot pair from `spotMeta` if the owner confirms spot.
- **Required correction:** Ask whether the owner trades Hyperliquid BTC perpetual or BTC/USDC spot. Configure Binance BTCUSDC fallback using the matching market type (USD-M futures for perp; spot API for spot). No mixed spot/perpetual comparison or silent basis conversion. Q-005 is now resolved by HIST-20261210-009. Keep live activation pending only until actual exchange and failover staging tests pass.
- **Related:** Q-005, TD-032, DEC-021, PR #7.

### HIST-20261210-006 — Initial BTC system foundation and automated verification

- **Date:** 2026-12-10.
- **Type/status:** Implementation progress / first backend and frontend foundation CI-verified; not operational in staging.
- **Branch/PR:** `feat/btc-intelligence-core`, draft PR [#7](https://github.com/UBMPC/nexus/pull/7), targeting `feat/p11-13-frontend-shell`. PR #6 remains separate and unmerged.
- **Backend implemented:** FastAPI application and strict settings; Hyperliquid-primary REST snapshot adapter; Binance BTCUSDC fallback adapter; source-exclusive failover and three-consecutive-success Hyperliquid recovery; OHLC/candle ordering/freshness/gap and top-of-book validation; PostgreSQL SQLAlchemy models and Alembic migration for candles, quotes, signals, risk configs and system settings; repository backfill/idempotency; 1m indicators and derived 5m/15m trend context; preliminary multi-timeframe/order-book signal rules; signal expiry, invalidation, suspension and supersession; independent fail-closed risk calculation; persisted per-account manual-capital risk configuration and active-account selection; authenticated v1 API, signed HttpOnly browser sessions, login/logout and health routes.
- **Frontend implemented:** Authenticated production login screen; no token in local/session storage; source-labelled BTC market snapshot and 1m candlestick chart; latest signal detail and risk veto; manual account/risk configuration form; API polling; existing nine-section shell and explicit WIP sections preserved. Test-mode build bypass exists only for CI browser acceptance; production build always requires login.
- **Python CI:** [Run 48427409824](https://github.com/UBMPC/nexus/actions/runs/48427409824) passed. It verified the dependency lock, installed locked dependencies, applied the Alembic migration to a PostgreSQL 16 service, verified the schema, passed Ruff lint/format, strict mypy, environment smoke tests, dependency audit and **22 tests**, including PostgreSQL repository round-trip/idempotency.
- **Frontend CI:** [Run 48427409857](https://github.com/UBMPC/nexus/actions/runs/48427409857) passed frontend tests, TypeScript, production build, test-only browser build, Chromium responsive/keyboard checks and production authentication-screen verification.
- **Not yet verified:** No VPS backend/PostgreSQL deployment, real exchange response, confirmed spot/perpetual instrument mapping, live feed, WebSocket streaming, source failover against real exchange outages, sustained staging operation or manual owner browser acceptance. Owner has since confirmed BTCUSDC perpetual futures (HIST-20261210-009); real exchange and failover verification remain outstanding.
- **Next:** Confirm exact instrument type; build WebSocket/reconnect/recovery, market structure/range/regime analysis, supported derivatives context, news/catalysts and paper trading; deploy backend/PostgreSQL and API proxy to existing staging; run end-to-end source, persistence, signal, risk, UI and soak verification. No live order execution.


### HIST-20261210-007 — Automatic frontend-only staging deployment completed

- **Date:** 2026-12-10.
- **Type/status:** Deployment setup completion and verification.
- **Owner action:** The owner completed the one-time `nexus-deploy` account/key setup in Tabby, verified the VPS SSH host key and configured the GitHub repository secret and variables. The temporary root-side private-key copies were subsequently deleted; the GitHub Actions secret and deploy account's authorized public key remain in place.
- **Automation:** Repository variable `NEXUS_STAGING_DEPLOY_ENABLED=true`. Automatic deployment is restricted to pushes affecting `frontend/**` on `feat/p11-13-frontend-shell`, after full frontend CI/browser checks, with a current-branch-head guard and a separate deploy job.
- **Verification:** [Frontend run #160](https://github.com/UBMPC/nexus/actions/runs/48417575656) completed successfully. The `build` job passed locked install, UI tests, TypeScript, production build, Playwright/Chromium responsive/keyboard checks and artifact upload. The separate `deploy-staging` job passed branch-head validation, artifact download, strict SSH preparation, rsync publication and HTTPS verification.
- **Result:** Static frontend-only staging remains available at [https://nexus.ubmpc.com](https://nexus.ubmpc.com). This does not deploy the BTC backend, PostgreSQL, API or exchange feed; it does not merge/accept PR #6 or authorize production.
- **Remaining:** Backend/API and PostgreSQL staging deployment, API reverse-proxy configuration, live feed verification, end-to-end BTC system soak testing and manual frontend acceptance remain outstanding. See [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md).


### HIST-20261210-008 — Interactive Hyperliquid chart controls

- **Date:** 2026-12-10.
- **Type/status:** Frontend implementation committed; automated verification and manual parity check pending.
- **Owner feedback:** The initial chart was fast and visually close to Hyperliquid but lacked its interactivity, timeframe choices, panning and zooming. Owner directed that the chart be made interactive before continuing the main BTC intelligence objective.
- **Implemented:** Expanded timeframe selector (1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1d, 3d, 1w, 1M); drag-to-pan; wheel zoom; crosshair; UTC time and price axes; reset view; touch-friendly pointer handling. WebSocket status now waits for a valid candle update before displaying LIVE.
- **Data policy:** Public comparison chart remains Hyperliquid BTC perpetual only. It does not use Binance data or the backend failover adapter.
- **Commits:** chart component `d1fbf390dcc703dfd2b81638e521099cbe0de000`; chart CSS `c7806e2b0365ec01c12c1da9d1f074f2a55ebfd5`.
- **Not claimed:** CI, browser interaction, live chart accuracy, historical pagination beyond 500 loaded candles and exact parity with Hyperliquid have not yet been verified for this revision.
- **Next:** Verify this frontend revision, then continue the integrated BTC intelligence system through ingestion, persistence, analysis, signal lifecycle, risk veto, API, frontend integration and staging soak. No live order execution.


### HIST-20261210-009 — BTC perpetual market type confirmed

- **Date:** 2026-12-10.
- **Type/status:** Owner clarification / Q-005 resolved.
- **Owner confirmation:** The owner confirmed the traded instrument is BTCUSDC perpetual futures on Hyperliquid, not spot. Binance fallback must be the matching BTCUSDC USDⓈ-M perpetual contract.
- **Implementation mapping:** Hyperliquid perpetual API coin `BTC`; Binance USDⓈ-M futures symbol `BTCUSDC` via `/fapi`. Spot market endpoints and BTCUSDT are not substitutes.
- **Effect:** Resolve Q-005 and remove the market-type assumption blocker. Existing backend market identity `BTC-USDC-PERP` and adapter mapping match the confirmed intent.
- **Still unverified:** Live Hyperliquid/Binance API responses, source failover/failback and sustained staging operation remain outstanding. This confirmation does not authorize live order execution.

### HIST-20261210-010 — Interactive BTC chart and paper-trading workflow

- **Date:** 2026-12-10.
- **Type/status:** BTC intelligence implementation / code complete for this slice; CI verified; staging deployment and owner live acceptance pending.
- **Chart:** Expanded Hyperliquid-only preview to 14 native intervals (1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1d, 3d, 1w, 1M); added drag-to-pan, wheel zoom, crosshair OHLC, UTC time and price axes, reset view. Browser checks cover interval changes, wheel event and reset. Loaded history is capped at 500 candles pending a deeper-history requirement.
- **Paper trading:** Added domain exit rules, persistent paper_trades table (migration 0002_paper_trading), account-scoped repository lifecycle, source-bound suspension/resumption, feed-loss suspension, authenticated API and Performance UI. Risk-approved ACTIVE signals only; one open/suspended trade per account/instrument; completed 1m candle exit logic; stop-first ambiguous-bar resolution; gross PnL excludes fees, funding and slippage. Simulation only; no exchange orders.
- **Verification:** Python CI #745 passed PostgreSQL migration/schema, Ruff, strict mypy, 33 tests and dependency audit. Frontend CI #344 passed tests, production build and Playwright browser checks. These were PR checks; current-head push deployment and live acceptance remain outstanding.
- **Owner constraints:** Hyperliquid BTC perpetual remains primary. Binance USDⓈ-M BTCUSDC perpetual remains fallback-only for the main system; no spot/BTCUSDT substitution or silent venue blending. Public chart preview remains Hyperliquid-only. Q-005 resolved per HIST-20261210-009.
- **Next:** Complete news/catalyst ingestion and remaining intelligence integration; deploy backend and current frontend to staging; validate live data, failover/failback, chart parity, signal lifecycle and paper simulation under a monitored soak. No live trading execution.


## 2026-12-10 — BTC signal-engine research and indicator work

The owner emphasized that signal quality is a critical dependency for eventual real-money decisions and requested independent Claude/Gemini cross-checks after implementation. Added `docs/BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md` defining causal features, signal-family hypotheses, costs, backtest methodology, walk-forward/holdout gates, calibration, uncertainty, immutable signal records, tests and release stages. Recorded the requirement in Owner Requirements, Task Board and AI Handoff.

Code inspection identified that the current 0–100 signal quality score is an arbitrary additive heuristic, not a calibrated probability or demonstrated edge; dedicated signal tests are thin. Corrected RSI and ATR from simple trailing-period averages to Wilder recursive smoothing over the full available history. Added deterministic regression tests for RSI/ATR formulas and edge cases. Relevant commits: `aac36ccc6d92270bd4d0612220bafe1bc7d7b08b` (research spec), `505717b4ff0507dcdda3597244cb8a2886ef2e52` (Wilder RSI/ATR), `f57bf985d3bfc47f08f1ec6156c364e9cf0e63ca` (RSI tests), `6427b45a5c2fbb505cc30ed90025768e3880f40d` (ATR test). Latest CI is queued/in progress; verification is not yet claimed. No live orders are authorized.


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

### HIST-20261210-001 — Causal single-signal backtest evaluator
- **Type/status:** BTC intelligence research foundation / Implemented; CI and independent review pending.
- **Change:** Added a deterministic single-signal path evaluator. Entry uses the next eligible candle open; input candles must be strictly later than the decision candle and chronologically ordered; stop wins same-candle stop/target collisions; expiry marks at the final eligible close. Explicit fee, spread, slippage and signed funding assumptions produce gross and net basis-point returns.
- **Tests:** Added long/short outcome tests, next-open entry, conservative collision, cost arithmetic, expiry, no-future-candle, ordering and invalid-cost cases.
- **Limitations:** Not a portfolio simulator and not yet connected to historical ingestion or production signal replay. No partial fills, variable fee tiers, historical funding events, impact, latency or margin model. No edge/profitability claim.
- **Commits:** See PR #7 history; verify current branch head and CI before treating as verified.
- **Related:** [BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md](BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).

### HIST-20261210-002 — Sequential backtest summary metrics
- **Type/status:** BTC intelligence research foundation / Implemented; CI pending.
- **Change:** Added a sequential non-overlapping trade summary for sample count, win/loss/breakeven counts, win rate, mean net return, profit factor and cumulative-bps drawdown. Overlapping trades are rejected pending proper portfolio accounting; profit factor is undefined when no losses exist.
- **Tests:** Added summary arithmetic, no-loss profit-factor and ordering/overlap rejection tests.
- **Limitations:** Descriptive sequential statistics only; no confidence intervals, Sharpe/Sortino, capital/margin/exposure accounting, portfolio equity curve or regime attribution.
- **Related:** [BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md](BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md), [TASK_BOARD.md](TASK_BOARD.md), [AI_HANDOFF.md](AI_HANDOFF.md).


### HIST-20261210-011 — Backtest path continuity and production replay constraint
- **Date:** 2026-12-10.
- **Type/status:** Quantitative research data-integrity correction; code and regression tests committed; CI pending.
- **Change:** evaluate_signal_path now requires the first eligible post-decision candle to be exactly one minute after the decision candle and every subsequent eligible candle in the evaluation window to be exactly one minute apart. Missing bars are rejected rather than interpolated or treated as continuous exposure.
- **Tests added:** Missing first post-decision candle and internal one-minute gap.
- **Commits:** implementation 43eb8a4629e2ff959f3f37a9a494a916eeb034c7; tests 6e0eb3d1584024503b4b74a4d748b0d6c9f2ab1b; research spec 0626287ed80cba2fe03fe48a5c4133ff2c62238c.
- **Important integration finding:** The current production generate_signal requires live order-book imbalance for directional setups. Historical OHLCV alone cannot reproduce this gate. A faithful historical replay must use timestamped historical order-book data, or a separately specified/versioned OHLCV-only strategy with its own independent evaluation. Do not fabricate historical book state or claim an OHLCV-only replay is the production strategy.
- **Verification:** CI for the resulting branch head is not yet verified. No performance or profitability claim follows from this safeguard.
- **Next:** Build the production-path replay with explicit historical feature availability, risk approval and venue provenance; preserve Hyperliquid primary / Binance BTCUSDC perpetual fallback-only source isolation.

- **Follow-up:** Replay now validates one-minute continuity across the entire input series before invoking the signal factory, including no-signal periods. Added a regression test proving a gap is rejected even when the factory always returns no signal. Commits: implementation 68b4c6ef92954cec9b133a3e7b86b5543326ddd5; test ea93575b26add17d465268053e4302215ccad5fd. Latest-head CI pending.

- **CI finding and correction:** Python run 910 failed at Ruff lint (RUF007 for successive-pair zip usage in backtesting and I001 in test imports). Replaced those adjacent-pair loops with itertools.pairwise and sorted the test imports. PostgreSQL migrations/schema checks passed before lint stopped the job. Fresh CI is required; no full pass is claimed.


### HIST-20261210-012 — Production-path replay and expiry-boundary correction
- **Date:** 2026-12-10.
- **Change:** Added `backend/nexus/domain/production_replay.py` to run the existing indicator, signal and risk functions in causal order. It consumes a single-source candle dataset and timestamped order-book snapshots from the same venue, selects only observations at or before the decision time, enforces a configurable freshness ceiling (10 seconds by default), and never fabricates order-book imbalance. It reports book coverage, no-trade decisions, risk rejects/approvals, censored outcomes, trades and sequential summary statistics.
- **Tests:** Added coverage for real indicator invocation, missing/stale book coverage, cross-venue rejection, future-book look-ahead prevention and the manual risk-configuration gate.
- **Expiry correction:** Signals now expire at the decision candle's six-minute boundary (one minute to candle completion plus five-minute signal life). Backtests require a candle at the expiry boundary when no earlier stop/target occurs, use its open as the expiry exit, and refuse to label truncated data as expired. Stop/target exits use the completed candle boundary as their conservative timestamp.
- **Limitations:** No historical order-book download/ingestion or provenance manifest has yet been implemented. A caller must supply verified single-venue data. No strategy performance or profitability conclusion follows from this engine.
- **CI:** Latest observed Python run failed at Ruff import-block formatting and an undefined UTC symbol; both corrections are included in this commit. Fresh CI verification pending.

- **CI follow-up:** Latest Python run passed dependency lock, installation, PostgreSQL migrations and schema verification, then failed only at Ruff I001 in `production_replay.py`. Adjusted the module import-block spacing; full lint, format, mypy, pytest and audit remain unverified until the next run.

- **Formatter follow-up:** CI lint passed. Ruff formatter identified seven files with canonical layout differences; exact formatter diffs were applied and the temporary `--diff` diagnostic was removed from Python CI. Full verification remains pending.

- **CI progress:** On the current production replay branch, dependency lock/install, PostgreSQL migration/schema checks, Ruff lint and Ruff format passed. Strict mypy reported two test-fixture typing errors in `tests/unit/test_signals.py`; the Literal annotation and typed dynamic override correction are committed. Unit tests and pip-audit have not yet been verified.

- **CI follow-up:** The typing corrections removed the two mypy errors, but the next run stopped at Ruff I001 in `tests/unit/test_signals.py`. Simplified the dynamic test override to a local `arg-type` ignore and removed unnecessary typing imports; final verification pending.

- **CI test correction:** Ruff lint, Ruff format and strict mypy passed. Pytest isolated one stale fixture: the timestamp-mismatch test returned a signal matching the first decision candle, so the new expiry-censoring guard correctly raised first. Updated the factory to emit the deliberately stale signal only on the second prefix, exercising the intended mismatch check. Full suite rerun pending.


### HIST-20261210-013 — Causal order-book receipt timestamps and replay data retrieval
- **Date:** 2026-12-10.
- **Finding:** Quote persistence previously used snapshot poll time. For WebSocket data this could be later than the book event's actual local arrival and could falsely make an old book sample appear available at a later decision timestamp.
- **Correction:** `MarketSnapshot` now has optional `book_received_at` and `book_observed_at`. Hyperliquid stores local WebSocket message-receipt time separately from exchange event time (which remains the freshness check). Hyperliquid and Binance REST adapters timestamp book observations after their responses arrive. Quote persistence keys and stores observations by book-receipt time, deduplicating repeated polls of the same WebSocket book.
- **Data access:** Added `MarketRepository.historical_replay_data` to load one venue's 1m candles and quote/book observations over an aware, end-exclusive interval. It filters by instrument and source, restores UTC awareness for SQLite-compatible reads, and fails closed on invalid bounds or exceeded row limits rather than silently truncating.
- **Tests:** Added validation for book receipt time after snapshot time, WebSocket event-time vs local receipt-time separation, repository retrieval and source isolation.
- **Migration:** None; the existing `market_quotes.received_at` column now stores the actual local book-observation receipt time.
- **Verification:** CI pending; no claim of full verification until the latest Python run passes.

- **Follow-up schema correction:** Kept `market_quotes.received_at` as snapshot/poll time and introduced nullable `book_received_at` for the actual local book-observation receipt. The replay loader excludes legacy rows with NULL book timestamps, avoiding false historical precision. Added migration `0003_quote_book_receipt_time` and a schema-verification check. Binance lint also identified an unused pre-request timestamp after moving receipt time to response completion; removed it. CI pending.

- **Follow-up:** Added local WebSocket receipt-time freshness alongside exchange event-time freshness and normalized repository query bounds to UTC. The prior run passed migration/schema and Ruff lint; formatter identified only two test-file formatting differences, now corrected. CI rerun pending.

- **CI follow-up:** Latest run passed PostgreSQL migration/schema and Ruff lint. Ruff format identified one repository bounds-validation condition; corrected to formatter's canonical layout. Remaining checks pending.

- **Application orchestration:** Added `HistoricalBacktestService` to join persisted venue-isolated candles/book observations with the production signal/risk replay. Enforces full interval coverage, warm-up plus expiry horizon, non-empty timestamped book history, explicit execution costs and complete risk configuration. Returns source, requested/actual bounds, dataset row counts and replay result. Tests cover success and key rejection paths. API/UI integration pending.

- **Service refinement:** Execution-cost validation now occurs before database retrieval; complete-interval rejection message is concise and explicit. Authenticated API integration remains pending.

- **CI correction:** Initial service run passed migrations/schema then failed only at Ruff I001 import ordering. Reordered the uppercase warm-up constant before class imports. Full verification pending.

- **Formatter follow-up:** Lint passed; Ruff format flagged one unnecessary multiline repository call in the service. Collapsed to canonical single-line form. Full verification pending.


### HIST-20261210-015 — Authenticated historical backtest API
- **Date:** 2026-12-10.
- **Endpoint:** `POST /api/v1/backtesting/run` using existing authenticated session/bearer access.
- **Inputs:** One explicit venue, aware interval, per-side fees, round-trip spread, per-side slippage, supplied long funding assumption; active account risk config is read from the running MarketService.
- **Outputs:** Source/time provenance, candle/book counts, decision and book coverage, no-trade/risk/censored counters, sequential summary and per-trade bps results.
- **Safety:** Historical-replay-only; no live orders. Response discloses no portfolio equity curve and no reconstructed historical funding schedule.
- **Status:** Route tests and CI verification pending.


### HIST-20261211-001 — Production replay funnel accounting
- **Date:** 2026-12-11.
- **Change:** Split candles suppressed while a prior simulated position remains open from actual production-signal decisions. Added explicit count for risk-approved setups that do not achieve a valid entry. End-of-dataset censoring remains separate.
- **Reason:** Previously `decisions` incremented before the open-position guard, so the reported decision count included candles where the strategy was never invoked. This made coverage/funnel denominators misleading.
- **Tests:** Added a risk-approved directional replay case that verifies three sequential stop-first trades, three suppressed opportunities, four actual strategy evaluations and one censored final setup on a controlled fixture.
- **Commits:** implementation 923941e3dbd21e8815e285c2d0ab7524d8b4e463; tests 442a67d7ce7978e5a6af6d8d0980974de13c2305.
- **Verification:** CI for this change is pending; test expectations are not represented as executed results.

- **API follow-through:** `POST /api/v1/backtesting/run` now includes `suppressed_while_open` and `entry_skipped` in `data_quality`, preserving separate replay funnel categories for clients. API specification updated. Commits: route 3443ea7118df631fd63d4d0445279b96fbf50b83; API docs 96f05fe00c1ff7cb156faa1395abac271b559c84. Latest CI pending.

- **Historical quote provenance:** Production replay now sets `MarketSnapshot.book_received_at` from the selected persisted order-book observation timestamp. Added a regression test verifying a quote received two seconds before the candle decision remains timestamped two seconds earlier. Commits: implementation 69fb6f063e0bcbcea4e66f950bfccafcb98b48ec; test 751146e71f0ad867bfdd034838a27b872a23a464; test typing correction 7e4a97380b509b474a2f30015c07362791bcae81.
- **Execution realism caveat:** Replay still assumes decision at the candle boundary and next-candle-open fills. This is an idealized latency assumption, not a verified representation of live processing delay or quote-level execution. Model this before claiming execution-realistic performance.

- **Live analysis retry fix:** `MarketService._recalculate` now updates `_last_analysis_key` only after indicators, signal generation and risk evaluation all complete. Previously, an exception after setting the key prevented retrying the same candle; the next poll could then clear the error without a fresh analysis. Added a transient-failure retry test and verified the intended behavior in test design; CI remains pending. Commits: implementation 336b7b6c3bf59f8ae6e4d008d3a32638220ec2c4; test 3f11e1b4de1e998dfd22d3835672d726a2c05226; typed test cleanup 7e5259389765f6eb7997cf00aae6ed3cd337361a.


### Signal generation versus executable candle timing — 2026-12-11
- **Problem:** Live signal analysis can finish seconds after the next one-minute candle has already opened. A replay that fills at that candle's open would use a price that occurred before the signal existed; its earlier high/low could also falsely trigger a stop or target.
- **Change:** `evaluate_signal_path` now validates timezone-aware `generated_at`, rejects generation before the completed decision-candle boundary, and selects only candles whose open timestamp is at or after actual signal generation. A partially elapsed candle is excluded from both entry and exit-path evaluation.
- **Tests added:** delayed generation skips the partially elapsed candle and its pre-entry extremes; no subsequent eligible candle yields no fill; naive generation timestamps and pre-boundary generation are rejected.
- **Scope caveat:** The production replay still assigns decision time to the completed-candle boundary. Historical processing latency, timestamped executable bid/ask fills and market impact remain to be implemented before execution realism can be claimed.
- **Commits:** evaluator b1d6c03903b1f6f6178dcfa3a31df18b3e0ffdaf; tests f66b2ea2ab88552a769ad5556801e7b8c5a09e9a.
- **Verification:** Python CI is pending for the latest commits; do not treat the regression tests as passing until CI completes.


### Historical replay coverage visibility — 2026-12-11
- **Problem:** The backtest endpoint required a complete interval and fresh same-venue order-book observations, but users had no direct way to inspect stored coverage before requesting a replay.
- **Change:** Added a coverage report in `HistoricalBacktestService` and authenticated `GET /api/v1/backtesting/coverage`. It reports expected/available candles, continuity/gaps, invalid records, order-book observations, and fresh-book availability at the same decision boundaries used by production replay. Hyperliquid and Binance BTCUSDC remain isolated.
- **Readiness semantics:** `replay_ready` means the interval is complete, minimum warm-up history exists, stored candle/book records validate, and at least one decision has a fresh book. It is not an edge/profitability assessment and does not require 100% book coverage; callers must inspect the explicit coverage percentage and missing-book count.
- **Tests:** Added service tests for complete candle/book coverage, a missing minute, and stale book observations. Route-level API tests are still pending.
- **Verification:** Latest CI pending; no staging or persisted-data verification yet.


## 2026-12-13 — API test independence and chart stale-feed recovery

- **API test harness:** Replaced the new historical coverage API tests' dependency on FastAPI TestClient with a direct ASGI request harness. The installed Starlette version required httpx2, which was not part of the locked development dependencies; the test now exercises the actual FastAPI router without adding that dependency.
- **Formatting follow-up:** The first rerun reached Ruff formatting and identified one test-file formatting difference. Applied the exact formatter layout and started a new Python CI run.
- **Chart recovery:** The Hyperliquid chart previously changed its status to reconnecting when candle messages became stale but did not close the still-open WebSocket. It now closes a stale open socket after 15 seconds, allowing the existing close handler and exponential retry path to reconnect. The timeout also detects a socket that opened but never delivered a valid candle.
- **Verification:** Latest Python CI and Frontend CI are running on the current branch head. Earlier runs are superseded/cancelled; no passing result is claimed yet.
- **Scope:** No Binance/Hyperliquid source hierarchy change, no live orders, no production trading, no PR merge and no VPS action.
- **Next:** Add a dedicated chart stale-feed regression test; build portfolio-aware replay accounting and continue statistical validation.


### HIST-20261213-001 — Compounded portfolio accounting in production replay
- **Date:** 2026-12-13.
- **Change:** Added `backend/nexus/domain/portfolio.py` and connected it to the production-faithful historical replay. Each sequential trade is sized from the current simulated equity, configured risk fraction, maximum notional fraction, actual next-open fill and signal stop distance. Realized PnL is applied to equity before the next trade is sized.
- **Outputs:** Per-trade quantity, notional, stop-risk amount, equity before/after and net PnL; portfolio summary includes initial/final equity, net return percentage, trade count, wins/losses, peak-to-trough percentage drawdown and a bankruptcy flag. The authenticated replay API exposes `portfolio_summary` and `portfolio_trades`.
- **Tests:** Added deterministic coverage for equity compounding, dynamic sizing, risk and notional limits, percentage drawdown, invalid configuration, depleted-equity stop and production-replay integration.
- **Method:** Quantity = minimum of risk-budget quantity and max-notional quantity. PnL = actual entry notional × net trade return bps / 10,000. The replay remains one position at a time.
- **Limitations:** No exchange leverage/margin tiers, maintenance margin, liquidation, partial fills, queue position, market impact, historical funding schedule or concurrent positions. Not a complete derivatives-account simulator; no profitability claim.
- **Verification:** Latest Python and Frontend workflows were queued on the current branch head at documentation time. Do not treat as CI-verified until completed.
- **Scope:** Historical simulation only. No live order execution, production trading, merge or VPS change.


### HIST-20261213-002 — Dynamic-equity risk approvals
- **Problem:** Portfolio sizing compounded equity after each closed trade, but subsequent signal risk approval still received the original configured capital. This made the risk gate inconsistent with the simulated account path.
- **Change:** Production replay now updates running portfolio equity immediately after each completed trade and passes that current equity into the next risk evaluation. The immutable owner-configured risk fraction and max-notional fraction are preserved. Actual-fill sizing remains calculated by the portfolio accounting model.
- **Regression:** Added an integration assertion proving that consecutive losing trades reduce the capital supplied to subsequent risk evaluations.
- **Scope:** Sequential historical simulation only; no live trading, merge, or VPS change.
- **Verification:** Latest CI pending; no pass claimed until the current head completes.


### HIST-20261213-003 — Clarify portfolio drawdown basis
- **Change:** The historical replay API now explicitly states that portfolio maximum drawdown is calculated from closed-trade realized equity only.
- **Limitation:** Intratrade unrealized adverse excursion, liquidation and margin depletion are not captured. This is not a full account-level maximum drawdown measure.


### HIST-20261213-004 — Production replay exit-boundary lockout correction
- **Failure:** Python CI exposed a mismatch in the controlled production-replay fixture: the implementation counted four suppressed opportunities where the documented replay funnel expected three.
- **Root cause:** The open-position lockout compared the decision candle's opening timestamp with the prior trade's exit timestamp, even though strategy decisions are available at the completed-candle boundary one minute later. This suppressed the first eligible post-exit decision as well as the decision made at the exit boundary.
- **Correction:** Compare the actual decision timestamp (`decision_at`) with the prior exit timestamp. A decision at the exit boundary remains suppressed conservatively; the next completed-candle decision is eligible.
- **Regression expectations:** The fixture now expects three suppressed opportunities, four evaluated/risk-checked decisions, three completed trades and one final censored setup. It also verifies the fourth risk check receives equity after all three realised losses (approximately 9,940.11992 from 10,000 initial capital).
- **Commits:** implementation bdf43a5825cc29e4047f718f18e6646ed4236c9e; regression test 837f98c6ea393a499a8ac909071940baddb97dea.
- **Verification:** CI has been triggered by the latest branch commits; results pending. No pass is claimed until the latest head completes.
- **Scope:** Historical simulation only. No merge, production deployment, live orders or live trading.



### HIST-20261213-005 — Owner clarification: Nexus purpose, quantitative research and documentation completeness
- **Type/status:** Owner question and scope clarification; recorded, not a new implementation approval.
- **Discussion:** The owner asked whether every discussion, approval, decision, completed item and remaining item is being preserved in GitHub, and whether the current development is for “quantum research” in trade analysis.
- **Documentation answer:** The repository's existing canonical recordkeeping rule requires every material Nexus discussion/outcome to be captured in the appropriate records, not as a verbatim chat transcript. This includes requirements, proposals, corrections, decisions, rejections, approvals, unresolved questions, rationale, implementation commits, verification evidence, pending work and authorization boundaries. The latest records did not yet capture every material historical detail; this clarification is therefore recorded explicitly. See PROJECT_RECORDS.md and docs/README.md for the governing workflow.
- **Product purpose:** Nexus is UBMPC's cloud-first, venue-agnostic, multi-asset trading-intelligence and control platform; Nexus Terminal is its interface. BTC is the first operational instrument, not the permanent asset limit. The platform's intended intelligence combines technical/chart and market-structure analysis with catalysts, news, macro, sentiment and cross-market context; it ranks LONG, SHORT or NO TRADE, evaluates risk and records outcomes for quantitative evaluation/improvement. It is not an exchange. Any future execution is subject to the existing authorization boundaries.
- **Terminology clarification:** The current research is conventional **quantitative financial/trading research**, not quantum-computing research. The current PR #7 work is a classical Python historical signal replay and sequential portfolio/risk-accounting foundation. It tests causal signal evaluation, one-position sequencing, dynamic equity, risk approvals, simulated fills, costs and drawdown assumptions. It is one component of the broader BTC intelligence build, not the whole Nexus product and not proof of profitability.
- **Quantum-computing boundary:** Quantum computing/quantum algorithms are not part of the currently approved BTC implementation scope. This entry does not permanently prohibit future research; any future quantum-computing work would require a separately defined and authorized scope rather than being silently added to PR #7.
- **Approval status:** No new feature approval, scope expansion, live-trading authorization or waiver of existing review/approval gates was requested or granted in this discussion.
- **Follow-through:** README, AI handoff and owner requirements were clarified to state the product purpose and distinguish quantitative research from quantum computing. Continue updating the appropriate canonical records for each subsequent material project outcome.

### HIST-20261213-006 — Owner clarification: comprehensive event-aware trading intelligence
- **Date:** 2026-12-13.
- **Type/status:** Owner product-requirement clarification; records the intended quality and breadth of market intelligence. It is not a new provider approval, paid-service approval, scope expansion beyond the existing BTC MOBE order, or live-trading authorization.
- **Owner intent:** Nexus should be a powerful overall trading-analysis system that produces properly researched LONG, SHORT or NO TRADE signals after analysing the full relevant market context, not just chart indicators or historical backtests.
- **Required evidence domains:** Technical charts and multi-timeframe structure; market structure, liquidity, volume and order flow; derivatives conditions; global news and event catalysts; macroeconomic and central-bank developments; regulation; institutional/ETF flows; exchange, custody, protocol and cryptographic security developments; sentiment; geopolitical events; and relevant cross-market context. Data should be included only where its source, freshness and relevance can be established.
- **Breaking-event example:** The owner cited reports about a potential Bitcoin vulnerability and AI-related security research as an example of a catalyst that may rapidly change market expectations and price. This is an illustrative scenario, not a factual finding that Bitcoin was compromised or that the cited report was verified.
- **Expected event workflow:** Detect material developments promptly; retain source URL, publisher, publication/update timestamp and retrieval time; corroborate important claims; distinguish confirmed information from speculation, false/outdated claims and sensational headlines; assess the technical/economic mechanism and affected assets; estimate plausible impact horizon and uncertainty; compare the thesis with live market reaction; then integrate the event with chart/market/derivatives evidence and independent risk controls.
- **Signal quality:** A signal should state its thesis, supporting and opposing evidence, catalyst/source confidence and freshness, market confirmation, time horizon, entry conditions, invalidation, risk and reasons for NO TRADE. News alone must not trigger an unverified trade. Missing, stale, contradictory or low-confidence inputs must reduce confidence or cause abstention rather than fabricated certainty.
- **Performance honesty:** Timely detection and sound analysis are goals, not guarantees. Nexus cannot promise detection of every event, predictability or profitable trades; latency, coverage gaps and uncertainty must be explicit and performance must be validated.
- **Scope relationship:** This expands the specificity of the existing news/catalyst and integrated market-intelligence requirement already covered by DEC-002 and the 2026-12-10 MOBE authorization. Initial operational asset remains BTC. No new data provider, paid service, unrelated asset class, live order execution or production trading is authorized by this clarification.
- **Documentation:** Owner Requirements, Decision Register, Task Board and AI Handoff updated to preserve this requirement and identify remaining work.

### HIST-20261213-007 — Correct final-censored-setup regression fixture
- **Date:** 2026-12-13.
- **Finding:** The PR #7 Python CI run on the previous head failed one assertion in `test_production_replay_counts_only_evaluated_decisions_and_executes_risk_approved_setups`. The test expected the final eligible setup to be censored, but the fixture's final candle also touched the LONG stop, so the replay correctly recorded a fourth completed trade instead.
- **Correction:** Changed only the final candle in the controlled fixture to a narrow range that touches neither stop nor target and leaves insufficient candles to reach signal expiry. This preserves the intended end-of-sample censoring scenario without changing production replay logic or weakening assertions.
- **Commit:** `e2666fe96cdf8aa7c5fc5e7555a00d49f33a2b45`.
- **Verification:** New Python and frontend PR checks were triggered on this code head. Results pending; do not claim CI pass until completed.
- **Scope:** Regression-test fixture only. No strategy behavior, live execution, merge, staging deployment or production authorization changed.

### HIST-20261213-008 — Correct venue-specific historical funding price basis
- **Date:** 2026-12-13.
- **Finding:** Review against the official venue documentation showed that a generic event-mark-price formula is incorrect for Hyperliquid. Hyperliquid's funding mechanics define payment using position size, oracle price and funding rate; its public `fundingHistory` response supplies the rate/time but not the historical oracle price. The current `metaAndAssetCtxs` endpoint's oracle price cannot be substituted for a historical event price. See [Hyperliquid funding mechanics](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding) and [perpetual info endpoint](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint/perpetuals).
- **Binance distinction:** Binance USDⓈ-M `/fapi/v1/fundingRate` returns the mark price associated with each funding charge, along with funding time, rate and rate type; `/fapi/v1/fundingInfo` reports adjusted interval/cap/floor information. See [official Binance USDⓈ-M market-data documentation](https://developers.binance.info/en/docs/catalog/core-trading-derivatives-trading-usd-m-futures/api/rest-api/market-data).
- **Correction:** Research specification now requires Hyperliquid historical oracle-price coverage (or account-specific actual funding ledger where appropriate) and Binance event mark price. If the correct reference price or schedule is missing, funding-adjusted PnL is unavailable/invalid; do not substitute mark for oracle or silently use zero.
- **Implementation status:** Specification corrected; adapters, persistence, event coverage validation and cashflow implementation remain outstanding.
- **Scope:** Documentation/mathematical correctness correction within existing BTC research scope. No new provider, paid service, asset, execution or production authorization.

### HIST-20261213-009 — Venue-aware historical funding ingestion foundation
- **Date:** 2026-12-13.
- **Implementation:** Added `backend/nexus/domain/funding.py` with validated venue-specific funding events, strict price-basis enforcement, signed long/short cashflow calculation and conservative strict-interior position/event boundary semantics. Added Hyperliquid BTC `fundingHistory` ingestion and paginated Binance USDⓈ-M BTCUSDC `fundingRate` ingestion, preserving raw payload, retrieval time, rate type where supplied and the venue-correct price basis.
- **Persistence:** Added `FundingEventRecord`, migration `0004_historical_funding_events`, database schema verification, and source-isolated repository save/load methods. Added domain, adapter and repository tests for sign handling, negative rates, missing/wrong price basis, event boundaries, pagination, source identity and persistence idempotency.
- **Mathematical safeguards:** Hyperliquid events are stored without a reference price because the public `fundingHistory` endpoint does not include historical oracle price. The calculation refuses exact cashflow without the required oracle price. Binance uses the event mark price returned with each USDⓈ-M funding-history record.
- **Verification:** On PR #7 head `8e1bdf7c072b6bafcfa5bbf3a64074b780a79092`, Python CI passed PostgreSQL migrations/schema verification, Ruff lint/format, strict MyPy, all 126 pytest tests and dependency audit. Frontend CI passed frontend tests, type-check/build, Chromium responsive/keyboard browser checks and production-authentication browser verification. Push-triggered Python CI was still pending at the time of this entry; PR checks passed.
- **Remaining:** Complete funding schedule/event/reference-price coverage validation, source a verified historical Hyperliquid BTC oracle-price series or actual account-specific ledger where appropriate, integrate exact funding cashflows into replay/API, and add replay-level funding tests. Do not claim funding-adjusted historical PnL is complete yet.
- **Scope:** Initial BTC research only. No additional provider, paid service, new asset, live order execution, production trading, PR merge or staging deployment was authorized.


### HIST-20261213-010 — Causal quote execution primitives
- **Date:** 2026-12-13.
- **Implementation:** Added `backend/nexus/domain/quote_execution.py` with a validated venue-specific historical quote model, strictly chronological source-isolated quote selection at or before simulated order arrival, explicit maximum-age rejection, and conservative top-of-book execution prices.
- **Side semantics:** LONG entry uses ask and LONG exit uses bid; SHORT entry uses bid and SHORT exit uses ask. The selector rejects future-only observations, stale observations, cross-venue quotes, naive timestamps and non-monotonic quote histories.
- **Tests:** Added `tests/unit/test_quote_execution.py` covering causal timestamp selection, stale/missing data, source isolation, ordering and all four side/action combinations.
- **Important boundary:** This is a tested domain primitive only. It is not yet wired into `replay_production_signal_series`; production replay still enters/exits using candle paths and fixed spread/slippage assumptions. No quote-cadence/freshness threshold has been selected because persisted quote coverage must first be measured. Top-of-book size is not a guarantee of fill capacity; partial fills, latency, stop/target order semantics and impact remain unimplemented.
- **Verification:** Commits `599afe08c45e66cba1f9af8b120ccfa627d3e768` (implementation) and `df1365387b89ee623efe189c4ee42a608e60dcb5` (tests) were pushed to PR #7 branch. CI was triggered; results must be checked on the latest head before marking verified.
- **Scope:** Initial BTC quantitative-research foundation only. No new provider, paid service, asset, merge, deployment, live order or production trading authorization.


### HIST-20261213-011 — Harden causal quote validation
- **Date:** 2026-12-13.
- **Correction:** Quote selection now validates the entire supplied chronological history and venue provenance rather than stopping validation at the first future observation. Executable-price selection explicitly rejects unknown trade directions and order actions.
- **Tests:** Added regression coverage for cross-venue data appearing after the arrival boundary and invalid direction/action values.
- **Commits:** `c61e2a20da22fcb401b194ba9577390dcb4b0853` and `01a92aee7a0a03c09664caa86aaa1541e454c77d`.
- **Verification:** Python CI for latest head was pending at documentation time. Do not mark verified until workflow completion.


### HIST-20261213-012 — Event-driven quote execution evaluator foundation
- **Date:** 2026-12-13.
- **Implementation:** Added `backend/nexus/domain/quote_replay.py`, a standalone evaluator for timestamped quote paths. It selects a causal same-venue entry quote at simulated order arrival, applies LONG-entry ask / SHORT-entry bid fills, and triggers stop/target exits from the executable side of subsequent observations (LONG exit bid; SHORT exit ask). If no trigger occurs, it uses the latest fresh causal quote at expiry.
- **Cost treatment:** Observed bid/ask already embeds spread, so the evaluator rejects a separate non-zero spread assumption to prevent double counting. It applies explicit per-side fees and adverse slippage; the existing flat funding assumption remains clearly separate and is not exact venue funding reconstruction.
- **Safeguards:** Rejects future/stale/missing quotes, cross-venue histories, invalid timestamp ordering, negative latency and unaligned signal state. Missing or stale expiry data raises rather than fabricating a fill.
- **Tests:** Added `tests/unit/test_quote_replay.py` for LONG/SHORT executable sides, stop/target behavior, expiry, latency, slippage/fees, spread double-counting and data-quality failures.
- **Verification status:** Implemented; CI verification pending on the latest branch head. Do not mark verified until Ruff, format, strict MyPy, PostgreSQL checks, full pytest and dependency audit pass.
- **Boundary:** This evaluator is a standalone domain foundation and is not yet integrated into `replay_production_signal_series` or the API. Existing production replay remains candle-based. It does not model queue position, partial fills, depth impact, maker/taker selection or liquidation.
- **Scope:** Initial BTC quantitative-research scope only. No provider, paid service, new asset, PR merge, VPS deployment, live order or production trading authorization.

### HIST-20261213-013 — Apply simulated latency to quote exits
- **Date:** 2026-12-13.
- **Correction:** The quote-path evaluator now applies the configured order latency to both entry and exit. A stop/target trigger is detected from a quote observation; the simulated exit fill is selected from the latest same-venue quote available at trigger time plus latency. Expiry exits are submitted at expiry and filled from the latest causal quote available at expiry plus latency.
- **Tests:** Added a regression proving that an exit uses a newer quote observed during the exit-latency window, and adjusted expected exit timestamps for latency.
- **Verification:** Python CI is pending on the latest code commit; do not mark verified until the complete workflow passes.
- **Boundary:** The evaluator remains standalone and is not integrated into production replay/API. This models sampled quote observations, not exchange queue position, partial fills, guaranteed depth, or target-limit queue priority.

### HIST-20261213-014 — Persisted historical quote retrieval for execution replay
- **Date:** 2026-12-13.
- **Implementation:** Added `MarketRepository.historical_execution_quotes()` to load BTC quote observations for exactly one requested venue, using the persisted `book_received_at` as the observation timestamp. Bounds are timezone-aware and end-exclusive; query limits are bounded and fail closed; rows are ordered and validated before returning domain quotes.
- **Data integrity:** Legacy records without an explicit book receipt timestamp are excluded rather than assigned a synthetic time. Aggregate `bid_depth` / `ask_depth` retain their meaning in `HistoricalQuote`; they are not treated as guaranteed top-of-book executable size or proof of fill capacity.
- **Tests:** Extended repository round-trip coverage to assert timestamps, bid/ask, depth, source isolation and empty results for another venue; added invalid-bound and invalid-limit tests.
- **Verification:** CI pending for the latest commit; do not mark verified until PostgreSQL migration/schema checks, Ruff, strict MyPy, pytest, smoke tests and dependency audit pass.
- **Boundary:** This makes persisted quote history available to research code; it does not yet connect `evaluate_quote_signal_path()` to `replay_production_signal_series()`. Production replay remains candle-based.

### HIST-20261218-015 — Integrated quote-driven production BTC replay
- **Date:** 2026-12-18.
- **Implementation:** Added `backend/nexus/domain/quote_production_replay.py` with `replay_production_quote_signal_series()`. This is a separate production-signal research path that reuses the actual indicator calculation, signal generation, risk approval, open-position suppression and sequential portfolio accounting while evaluating approved trades against persisted same-venue quote observations.
- **Execution semantics:** Signal snapshots use the latest fresh quote at or before the completed one-minute decision boundary. Entries use the latest causal quote at simulated order arrival; LONG entry is ask and exit is bid, SHORT entry is bid and exit is ask. Stop/target triggers and expiry fills use configured latency, with explicit fees and adverse slippage. Existing candle-based `replay_production_signal_series()` is unchanged as a comparison baseline.
- **Funding safeguard:** The integrated quote path rejects non-zero static funding-bps assumptions. Exact funding must be calculated from event-specific venue rates and the correct reference-price basis. Hyperliquid public funding records without historical oracle prices cannot produce exact cashflow and must remain unavailable rather than use a substituted price.
- **Tests:** Added `tests/unit/test_quote_production_replay.py` covering the integrated signal/risk/portfolio pipeline, quote stop exits, suppression while a position is open, censored end-of-sample coverage and rejection of static funding assumptions.
- **Verification status:** The previous CI exposed two strict-MyPy source-type errors in quote replay; both were corrected by passing the validated `Source` value to causal quote selection. The latest integrated implementation and tests are not yet CI-verified. Recheck the latest branch-head Python and frontend workflows before claiming verification.
- **Limitations:** This is sampled top-of-book research, not guaranteed exchange execution. It does not model queue position, target-limit priority, partial fills, market impact, liquidation or intratrade mark-to-market drawdown. It is not exposed as a live order path or API execution facility.
- **Scope:** BTC quantitative research within existing authorization. No new provider, paid service, asset, merge, VPS deployment, live order or production trading authorization.


## HIST-20261218-016 — Timestamped market catalyst assessment foundation

- **Owner context:** The BTC intelligence system must not rely on charts alone. Material news, technology/security developments, regulation, macro events and geopolitical catalysts can change crypto-market expectations and trigger volatility before conventional technical indicators fully react.
- **Implementation:** Added `backend/nexus/domain/catalysts.py` with immutable `MarketCatalyst` and `CatalystAssessment` records plus `assess_catalysts()`. Events retain publisher, source URL, publication and observation timestamps, event identity, direction, severity, BTC relevance, source reliability, verification status and concise summary.
- **Causal availability:** Assessment is explicitly `as_of`; events published or observed after that timestamp are excluded. Naive timestamps, future observation before publication, invalid scores, duplicate event IDs and invalid verification/direction values fail closed.
- **Evidence handling:** Reports are deduplicated per event and publisher, while independent publishers can corroborate the same event. Repeated articles from one publisher do not inflate corroboration. Unverified, disputed and false reports receive progressively lower weight; false claims contribute no directional weight. Catalyst influence decays with a configurable half-life.
- **Conflicting evidence:** Material bullish and bearish catalyst weights can yield `CONFLICTED`; the function does not force a long/short interpretation. The normalized score is an evidence-prioritisation heuristic, not a predicted return or a calibrated trading probability.
- **Tests:** Added `tests/unit/test_catalysts.py` for bearish/bullish bias, as-of exclusion, publisher deduplication, independent corroboration, conflict, verification discounting and invalid data.
- **Current boundary:** This is a domain foundation only. No news provider, RSS/API ingestion, NLP/LLM extraction, fact-checking workflow, historical catalyst database, live monitoring or signal-fusion integration has yet been implemented. The supplied event labels are trusted structured inputs; future ingestion must verify them and preserve original evidence/provenance.
- **Authorization:** Work remains within the existing BTC research scope and no-cost/public-source constraint. No paid data provider, new service, VPS deployment, PR merge, live order or production trading is authorized.


## HIST-20261218-017 — Bounded public RSS/Atom feed parser

- **Implementation:** Added `backend/nexus/infrastructure/news/feed_parser.py` and the news infrastructure package. `parse_news_feed()` parses RSS 2.0 and Atom 1.0 XML bytes without performing network access.
- **Preserved fields:** Publisher, stable article identity (GUID/Atom ID or URL fallback), title, HTTP(S) article URL, source publication timestamp and caller-supplied first-observed timestamp; bounded summary text and explicit skipped-entry count.
- **Data-quality/security behavior:** Requires timezone-aware observation and publication times, excludes future-dated entries, rejects oversized payloads, DTD/entity declarations, malformed XML, unsupported roots, credential-bearing/non-HTTP URLs and invalid configured limits. Malformed or duplicate individual entries are skipped and counted; no missing publication timestamp is fabricated.
- **Tests:** Added `tests/unit/test_news_feed_parser.py` for RSS/Atom parsing, timestamp preservation, future/malformed entry handling, URL validation, duplicate identities, DTD/entity rejection, XML errors and bounds.
- **Boundary:** This is a parser only. It does not fetch feeds, follow redirects, persist articles, classify catalysts, verify facts or connect news to trading signals. Network retrieval must separately enforce source allowlists, redirect validation, strict timeouts, response-size limits, retry/backoff and rate limits.
- **Authorization:** Public/no-cost news ingestion research within BTC scope. No paid provider, new service, VPS deployment, PR merge, live order or production trading is authorized.
