# Nexus AI and Collaborator Handoff

**Last reconciled:** 2026-12-08  
**Purpose:** Let ChatGPT, Claude, Gemini or a human collaborator resume the project from GitHub without relying on conversational memory.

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
- Active frontend work: branch `feat/p11-13-frontend-shell`, draft PR [#6](https://github.com/UBMPC/nexus/pull/6).
- PR #6 remains an open draft. Latest recorded implementation/test commit: `6fde6dee0ce6c869000ad3116dfb651c17b41c4a` (removed misleading static unread dot from empty Notifications inbox and cleaned its CSS); it passed Frontend CI #52 (ID `48159555679`) and Python CI #118 (ID `48159555673`). Frontend logs confirm ten UI tests, TypeScript and production build passed. Current source also includes mobile drawer modal semantics, Tab/Shift+Tab focus containment, body scroll lock/restoration. Always verify the live PR head and CI before acting.
- Frontend: React + TypeScript + Vite; nine main sections; persistent header bell opens a separate Notifications page; non-operational areas are WIP placeholders. Eight automated UI tests cover navigation, Notifications, WIP boundaries, safe BTC empty states, accessible mobile navigation state, backdrop dismissal, Escape dismissal and keyboard skip navigation. The shared sidebar now scrolls internally on short desktop and mobile viewports; the mobile drawer remains below the 62px header. Responsive sidebar source commit `333af294d3fd4437acf94fcab823e364ca038694` passed PR #6 Frontend CI run #42 (ID `48129725249`) and Python CI run #108 (ID `48129725281`). The subsequent head `85fe01c82b3913601767b4b9e137b6fa59a8af5e` passed Frontend CI #44 (ID `48130056642`) and Python CI #110 (ID `48130056662`). The further base-sidebar short-desktop-scroll refinement is committed as `81d643489ec8bdee22d7a096ab706cac4a3b1d7a` and passed Frontend CI #45 and Python CI #111. The subsequent mobile navigation focus refinement and regression assertions are committed as `977b963bfd1a39b992726405fb9616edc063eb58` and passed Frontend CI #48 and Python CI #114. A further modal focus-containment refinement is committed as `39eac6991bcf39562a39906d2149dc1944a60775` and passed Frontend CI #49 and Python CI #115. The subsequent mobile background-scroll lock and restoration is committed as `c736744cd9224fac811968a46cf50e31fc9365e2` and passed Frontend CI #50 and Python CI #116. The empty-inbox notification indicator correction is committed as `6fde6dee0ce6c869000ad3116dfb651c17b41c4a` and passed Frontend CI #52 and Python CI #118.
- Previously verified frontend source commit `b75f4c2475368cbd74f0099eb6042fa19511b770` passed Frontend CI run #32 (ID `48125486876`): `npm ci`, all seven UI tests, TypeScript check and production build. The subsequent skip-navigation implementation adds an eighth test. Frontend CI run #34 (ID `48126821922`) and Python CI run #100 (ID `48126822014`) both passed on implementation commit `6c10021d905a2d82a676315e88ab83093bdd50c4`; the later commits on the PR head update documentation only. Python CI run #98 (ID `48125486874`) also passed on the same commit. The notification bell's accessible open/close state is tested. Verify the live PR/CI state before acting.
- Exact dependency versions are pinned in `frontend/package.json`; `frontend/package-lock.json` is committed (npm lockfile v3, 233 package entries), and frontend CI uses `npm ci`.
- Initial automated UI tests are implemented with Vitest and React Testing Library: navigation structure, separate Notifications page, WIP/non-operational labels and BTC no-fabrication empty states. Frontend CI run #20 and Python CI run #86 passed on commit `3ff6451677636efd95920019d1be3bca9f6c431a`. Broader visual, responsive and accessibility review remains outstanding. Latest mobile-navigation source commit is `ba9411ecdbbb202a3a6b45737ef9362801f49289`; Frontend CI run #29 (ID `48124957832`) was in progress at the time of the latest update; verify live status.
- P11-13 is In Progress, not Verified or Owner Accepted.
- P11-06 backend modular-structure proposal is separate and remains blocked pending required technical review and implementation authorization. Do not implement it as part of P11-13.
- P11-01 and P11-02 are Owner Accepted; PRs #1 and #2 merged. PR #3 portability merged; PR #4 documentation record system merged. PR #5 backend structure remains draft/open. Verify live PR state before relying on this snapshot.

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
- VPS credentials were received. No SSH connection, VNC session, hardening, software installation, database setup, application runtime or deployment has occurred.
- Never ask the owner to paste root passwords, VNC passwords, private keys or tokens into chat or GitHub.
- The assistant has no direct SSH shell into this VPS. Be truthful about this; do not claim server access or command execution.
- Owner does not want Mac Terminal or local development dependencies. Prefer GitHub-hosted CI and browser/cloud workflows.
- The subdomain `nexus.ubmpc.com` has not been created/configured. The separate company website at `ubmpc.com` must not be changed.
- **Do not ask the owner to connect the VPS or create the subdomain yet.** Notify the owner when a concrete server task requires their connection, and separately when application deployment preparation requires DNS. Give exact, minimal instructions at that time.
- Before VPS provisioning/deployment, reconcile provider/region/storage facts and verify same-provider object storage, cost and recovery constraints. No extra host/provider/paid service without separate owner approval.

## 5. Governance — do not bypass

- Owner is final authority.
- Material design review follows the required ChatGPT/Claude/Gemini process; unanimous agreement is required where specified.
- Separate owner Master Approval is required where specified. AI agreement is not owner authorization.
- Phase 1.1 Master Approval covers the controlled Phase 1.1 task sequence only, subject to dependencies, safeguards and owner confirmation. It is not blanket production deployment or later-phase approval.
- The 2026-12-07 explicit master order bypassed unanimous review only for establishing the documentation-record system. It did not waive unrelated review or implementation gates.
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

1. Continue P11-13 frontend work on its feature branch; do not wait for VPS access.
2. Verify latest PR #6 CI after each relevant commit.
3. Keep the committed `frontend/package-lock.json` and locked `npm ci` workflow reproducible; do not require the owner's Mac.
4. Add appropriate automated frontend tests and review responsive/accessibility behavior.
5. Keep all non-BTC and unimplemented pages as honest WIP placeholders.
6. Update Task Board, Project History and relevant records with real commit/run evidence.
7. Keep PR #6 draft until lockfile, verification and required review/owner acceptance are complete.

## 8. When to involve the owner

Tell the owner explicitly when:
- VPS SSH access is genuinely required for a defined server task (first access should be used for access hardening and baseline work, not ad hoc deployment).
- The `nexus.ubmpc.com` DNS record is needed for a prepared application deployment.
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
