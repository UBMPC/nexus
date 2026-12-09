# UBMPC Nexus Terminal

Nexus is UBMPC's cloud-first market-intelligence platform. The product interface is the **Nexus Terminal**.

> **Project memory lives in this repository.** ChatGPT memory and chat history are not authoritative. Every material discussion, requirement, decision, approval, unresolved question, change and implementation outcome must be recorded in the linked project records.

## Current project status — 2026-12-09

- **Phase:** 1.1 foundation.
- **Current active work:** P11-13 frontend shell, in draft PR [#6](https://github.com/UBMPC/nexus/pull/6).
- **Frontend:** React + TypeScript + Vite shell with nine main sections, a separate Notifications page, WIP placeholders, BTC no-fabrication states, seventeen Vitest/React Testing Library tests, and Playwright/Chromium browser automation. Mobile navigation has a modal drawer with focus containment/restoration, background isolation and scroll locking; visible keyboard focus indicators are immediate 2px outlines. See the accessibility audit for completed automated evidence and outstanding real-world checks.
- **Verification:** [Frontend CI #100](https://github.com/UBMPC/nexus/actions/runs/48221038663) and [Python CI #166](https://github.com/UBMPC/nexus/actions/runs/48221038619) passed for the prior verified browser-test commit `ebb5f4676b997b1eabe7f687f4fa39abeb1601db`. Expanded tests now add 640px/320px reflow-width checks (200%/400%-equivalent layouts) and computed contrast sampling. A later run exposed a test-harness selector error, not a frontend defect; the script was corrected. [Frontend CI #108](https://github.com/UBMPC/nexus/actions/runs/48222524715) and [Python CI #174](https://github.com/UBMPC/nexus/actions/runs/48222524951) passed on the corrected expanded-test commit `c02eafa980296b1c39fc36adf69c93fcfc934643`, including 640px/320px reflow-width checks and targeted computed contrast samples. Documentation commit `da888be31ab92357a5b1b9e4d36186e032a1dbca` also passed [Frontend CI #120](https://github.com/UBMPC/nexus/actions/runs/48222854405) and [Python CI #186](https://github.com/UBMPC/nexus/actions/runs/48222855179); these runs validate the documentation-head commit and do not add functional browser coverage. Manual browser zoom, screen-reader, real-device touch and full rendered-state contrast review remain outstanding.
- **Not operational:** No connected backend, live BTC feed, signals, trading, database or production deployment.
- **VPS:** Contabo VPS purchased and credentials received. No SSH session, server hardening, runtime setup or deployment has occurred.
- **Domain:** `nexus.ubmpc.com` has not been created or configured. Wait until deployment preparation calls for it.
- **Governance:** P11-06 backend structure proposal remains separately gated; do not treat PR #6 as approval to implement it.

## Start here

1. **[AI / collaborator handoff](docs/AI_HANDOFF.md)** — current facts, workflow, constraints and what to do next.
2. **[Documentation index](docs/README.md)** — map of the project records and technical documents.
3. **[Canonical project records](docs/PROJECT_RECORDS.md)** — rules for preserving project memory and decisions.
4. **[Task Board](docs/TASK_BOARD.md)** — actual task status and acceptance evidence.
5. **[Project History](docs/PROJECT_HISTORY.md)** — chronological discussions, corrections and outcomes.
6. **[Frontend Accessibility and Responsive Review](docs/FRONTEND_ACCESSIBILITY_AUDIT.md)** — P11-13 source-level findings, contrast calculations and outstanding browser/device acceptance checklist.
7. **[Decision Register](docs/DECISION_REGISTER.md)** — settled decisions and their authority.
8. **[Open Questions](docs/OPEN_QUESTIONS.md)** — pending decisions, blockers and dependencies.
9. **[Approval Register](docs/APPROVAL_REGISTER.md)** — reviews, owner approvals and exact authorization scope.
10. **[Owner Requirements](docs/OWNER_REQUIREMENTS.md)** — consolidated owner instructions.
11. **[Master Blueprint v1.1](docs/MASTER_BLUEPRINT_V1.1.md)** — operative product and scope specification.

## Product scope

The complete nine-section Nexus Terminal interface is built from the beginning. Only the initial BTC trading-intelligence workflow is intended to become operational first. Other sections and capabilities must remain explicitly labelled Work in Progress until implemented and verified. Phase 1 does not authorize live order execution.

## Governance and public-repository safety

The repository is intentionally public for collaborator review. Never commit passwords, tokens, private keys, production secrets, database contents, encryption recovery keys, private infrastructure identifiers or monitoring heartbeat URLs. Owner decisions, technical review, unanimous agreement and separate implementation authorization are distinct gates; consult the approval register before acting.

## Historical blueprint

[Master Blueprint v1.0](docs/MASTER_BLUEPRINT_V1.0.md) is preserved as an incomplete historical archive and ends mid-sentence in Section 16 at “The mi”. [V1.1](docs/MASTER_BLUEPRINT_V1.1.md) is the operative consolidated specification.
