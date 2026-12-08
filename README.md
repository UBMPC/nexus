# UBMPC Nexus Terminal

Nexus is UBMPC's cloud-first market-intelligence platform. The product interface is the **Nexus Terminal**.

> **Project memory lives in this repository.** ChatGPT memory and chat history are not authoritative. Every material discussion, requirement, decision, approval, unresolved question, change and implementation outcome must be recorded in the linked project records.

## Current project status — 2026-12-08

- **Phase:** 1.1 foundation.
- **Current active work:** P11-13 frontend shell, in draft PR [#6](https://github.com/UBMPC/nexus/pull/6).
- **Frontend:** React + TypeScript + Vite; nine-section navigation, separate Notifications page, explicit WIP placeholders, committed npm lockfile and eight automated UI tests; mobile navigation supports backdrop and Escape dismissal; its drawer remains below the persistent mobile header.
- **Verification:** Previously verified seven-test source commit `b75f4c2475368cbd74f0099eb6042fa19511b770` passed [Frontend CI run #32](https://github.com/UBMPC/nexus/actions/runs/48125486876) and [Python CI run #98](https://github.com/UBMPC/nexus/actions/runs/48125486874). A keyboard skip-navigation link and eighth regression test were added in source commit `6c10021d905a2d82a676315e88ab83093bdd50c4`; [Frontend CI run #34](https://github.com/UBMPC/nexus/actions/runs/48126821922) and [Python CI run #100](https://github.com/UBMPC/nexus/actions/runs/48126822014) both passed on that source commit. Later PR-head commits update documentation only.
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
6. **[Decision Register](docs/DECISION_REGISTER.md)** — settled decisions and their authority.
7. **[Open Questions](docs/OPEN_QUESTIONS.md)** — pending decisions, blockers and dependencies.
8. **[Approval Register](docs/APPROVAL_REGISTER.md)** — reviews, owner approvals and exact authorization scope.
9. **[Owner Requirements](docs/OWNER_REQUIREMENTS.md)** — consolidated owner instructions.
10. **[Master Blueprint v1.1](docs/MASTER_BLUEPRINT_V1.1.md)** — operative product and scope specification.

## Product scope

The complete nine-section Nexus Terminal interface is built from the beginning. Only the initial BTC trading-intelligence workflow is intended to become operational first. Other sections and capabilities must remain explicitly labelled Work in Progress until implemented and verified. Phase 1 does not authorize live order execution.

## Governance and public-repository safety

The repository is intentionally public for collaborator review. Never commit passwords, tokens, private keys, production secrets, database contents, encryption recovery keys, private infrastructure identifiers or monitoring heartbeat URLs. Owner decisions, technical review, unanimous agreement and separate implementation authorization are distinct gates; consult the approval register before acting.

## Historical blueprint

[Master Blueprint v1.0](docs/MASTER_BLUEPRINT_V1.0.md) is preserved as an incomplete historical archive and ends mid-sentence in Section 16 at “The mi”. [V1.1](docs/MASTER_BLUEPRINT_V1.1.md) is the operative consolidated specification.
