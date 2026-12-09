# UBMPC Nexus Terminal

Nexus is UBMPC's cloud-first market-intelligence platform. The product interface is the **Nexus Terminal**.

> **Project memory lives in this repository.** ChatGPT memory and chat history are not authoritative. Every material discussion, requirement, decision, approval, unresolved question, change and implementation outcome must be recorded in the linked project records.

## Current project status — 2026-12-09

- **Phase:** 1.1 foundation.
- **Current active work:** P11-13 frontend shell, in draft PR [#6](https://github.com/UBMPC/nexus/pull/6).
- **Frontend:** React + TypeScript + Vite; nine-section navigation, separate Notifications page, explicit WIP placeholders, committed npm lockfile and seventeen automated UI tests; mobile drawer remains below the persistent header, hides the background and skip link from assistive technology while open, excludes its backdrop from keyboard navigation, restores focus on dismissal, traps keyboard Tab navigation and closes safely when crossing the desktop/mobile breakpoint; Chromium browser checks have been added to exercise responsive widths and keyboard behavior. the shared sidebar scrolls internally on short desktop and mobile screens.
- **Verification:** Latest source/test commit `21e8ba59ba9bd77c6e26bffd80fd14937db8607c` passed all seventeen Vitest tests, TypeScript checking and the Vite build, but [Frontend CI #95](https://github.com/UBMPC/nexus/actions/runs/48220434120) failed at its Chromium focus-outline assertion: the focused control matched `:focus-visible` but computed a zero-width outline. The cause was the quick-action card's blanket 180ms transition delaying the outline. Focus-visible controls now disable transitions, and the browser test asserts an immediate 2px outline. [Frontend CI #100](https://github.com/UBMPC/nexus/actions/runs/48221038663) has passed the unit tests, TypeScript check and build; Chromium validation is still running. Targeted small-text contrast corrections now include footer/sidebar microcopy and BTC helper text. The desktop short-viewport sidebar refinement is also verified by Frontend CI #45 and Python CI #111. See [Task Board](docs/TASK_BOARD.md) and [Project History](docs/PROJECT_HISTORY.md) for details.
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
