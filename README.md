# UBMPC Nexus Terminal

Nexus is UBMPC's cloud-first market-intelligence platform. The product interface is the **Nexus Terminal**.

> **Project memory lives in this repository.** ChatGPT memory and chat history are not authoritative. Every material discussion, requirement, decision, approval, unresolved question, change and implementation outcome must be recorded in the linked project records.

## Current project status — 2026-12-09

- **Phase:** 1.1 foundation.
- **Current active work:** P11-13 frontend shell, in draft PR [#6](https://github.com/UBMPC/nexus/pull/6).
- **Frontend:** React + TypeScript + Vite shell with nine main sections, a separate Notifications page, WIP placeholders, BTC no-fabrication states, seventeen Vitest/React Testing Library tests, and Playwright/Chromium browser automation. Mobile navigation has a modal drawer with focus containment/restoration, background isolation and scroll locking; visible keyboard focus indicators are immediate 2px outlines. See the accessibility audit for completed automated evidence and outstanding real-world checks.
- **Verification:** Latest live PR #6 head `0ed91abb2481c4cfd57e07f722cb8b1eaa021ece` passed [Frontend CI #125](https://github.com/UBMPC/nexus/actions/runs/48330159053) and [Python CI #191](https://github.com/UBMPC/nexus/actions/runs/48330159263). Frontend CI completed all seventeen UI tests, TypeScript check, Vite production build, Playwright installation and Chromium responsive/keyboard checks; Python CI completed lock verification, lint, formatting, strict typing, environment smoke tests and dependency audit. These automated checks do not replace manual browser zoom, screen-reader, real-device touch or comprehensive rendered-state contrast review; see the [manual acceptance guide](docs/FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md).
- **Not operational:** No connected backend, live BTC feed, signals, trading, database or production deployment.
- **VPS/staging:** Contabo VPS is connected through Tabby. Ubuntu 24.04.5 LTS baseline was inspected; Nginx is installed and active. The React/Vite frontend was built on the VPS and is served as static files from `/opt/nexus/frontend/dist`.
- **Public staging URL:** `https://nexus.ubmpc.com` is configured in Spaceship DNS and served by Nginx with a Let's Encrypt certificate. HTTPS, JavaScript and CSS endpoints returned HTTP 200; `certbot renew --dry-run` succeeded. This is a public **frontend-only staging preview**, not production.
- **Staging publication:** GitHub Actions automation is prepared on `feat/p11-13-frontend-shell`. After one-time dedicated SSH deploy-account/key and repository settings are configured, each frontend change is published automatically only after the complete frontend CI/browser checks pass. The deployment remains disabled until that setup is verified; see [VPS staging deployment](docs/VPS_STAGING_DEPLOYMENT.md).
- **Not operational:** Backend/API, live BTC feed, signals, database, paper trading and live trading are not connected. PR #6 remains separately governed; staging deployment does not merge or accept it.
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
