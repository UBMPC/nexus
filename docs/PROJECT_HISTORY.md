# Nexus Project History

Chronological project record. This is a concise decision-and-outcome history, not a verbatim chat transcript. New entries are appended; corrections and superseding decisions never erase earlier entries.

## 2026-12-08

### HIST-20261208-001 — P11-13 frontend shell implementation started
- **Type/status:** In-scope Phase 1.1 implementation / In Progress.
- **Discussion:** Owner reiterated that coding should begin immediately rather than continuing planning discussion. P11-13 is an independent task in the approved Phase 1.1 sequence and does not require implementing the pending P11-06 backend structure.
- **Outcome:** Started the frontend shell on branch `feat/p11-13-frontend-shell`. Added a React/TypeScript/Vite app with all nine main navigation sections, responsive terminal layout, a persistent header notification control opening a separate Notifications page, and explicit WIP placeholders for non-operational sections. Overview uses unavailable-state labels rather than invented market data, signals or performance.
- **Scope boundary:** No backend architecture implementation, API integration, live market feed, authentication, database, VPS access, deployment, production credentials or live trading. BTC is shown as the initial priority but is not represented as operational.
- **Verification status:** Initial source files committed to the feature branch. GitHub Actions type-check and production build passed on PR head `c08b363cbc45428150898c4614fa32f82f058634` (Frontend run #2, run ID `48118203469`). Dependency lockfile generation, automated UI tests, technical review and owner acceptance remain pending. No completion claim is made.
- **Related:** [TASK_BOARD.md](TASK_BOARD.md), [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md), [PR #6](https://github.com/UBMPC/nexus/pull/6).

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
