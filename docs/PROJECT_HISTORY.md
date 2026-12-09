# Nexus Project History

Chronological project record. This is a concise decision-and-outcome history, not a verbatim chat transcript. New entries are appended; corrections and superseding decisions never erase earlier entries.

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


### HIST-20261207-004 — P11-06 modular structure proposal prepared
- **Type/status:** Technical design proposal / Proposed; not approved or implemented.
- **Discussion:** The owner asked to continue Phase 1.1 while VPS delivery remains pending. A live repository inspection found the Python/CI and documentation foundation in place, with no application package yet. Existing architecture requires a provider-neutral backend, clear API/application/domain/persistence boundaries, a separate frontend and provider-specific deployment definitions.
- **Outcome:** Prepared [P11-06 modular structure proposal](P11-06_MODULAR_STRUCTURE_PROPOSAL.md). It recommends a single backend/nexus package with domain, application, infrastructure, API and cross-cutting boundaries introduced only as active tasks need them; no microservices or empty future packages.
- **Alternatives considered:** A root-level src/ layout and premature feature-specific packages were considered; the proposal favors backend/nexus to align with the existing documented backend/ portability inspection boundary and to keep feature packages deferred until needed.
- **Authorization boundary:** Documentation proposal only. No application code, package directories, deployment configuration, infrastructure, secrets or runtime state changed. The standing unanimous design-review and separate owner-approval gates remain applicable.
- **Related:** [P11-06 proposal](P11-06_MODULAR_STRUCTURE_PROPOSAL.md), [draft PR #5](https://github.com/UBMPC/nexus/pull/5), [Architecture](ARCHITECTURE.md), [Task Board](TASK_BOARD.md), Q-009.


### HIST-20261207-005 — Owner approved the P11-06 structure proposal
- **Type/status:** Owner approval / Approved at owner-decision stage; technical review gate remains open.
- **Discussion:** Following preparation of the bounded modular backend proposal in PR #5, the owner explicitly stated: “Owner approved”.
- **Outcome:** Record owner approval of the proposed P11-06 structure: one modular backend under backend/nexus, clear API/application/domain boundaries, infrastructure adapters behind application-owned ports, provider-specific operations isolated under deployment/, and no speculative empty future modules.
- **Authorization boundary:** This records the owner's approval of the proposed design. The standing unanimous ChatGPT/Claude/Gemini technical-review requirement remains outstanding. No implementation starts until that review is unanimous; no unrelated scope, production deployment, secrets or infrastructure changes are authorized.
- **Related:** [PR #5](https://github.com/UBMPC/nexus/pull/5), [proposal](P11-06_MODULAR_STRUCTURE_PROPOSAL.md), [APR-008](APPROVAL_REGISTER.md).


### HIST-20261209-001 — ChatGPT technical review of P11-06 proposal
- **Type/status:** Independent design review / ChatGPT verdict: **AGREE WITH CONDITIONS**. Claude and Gemini verdicts remain outstanding; no unanimous result and no implementation authorization.
- **Review scope:** Reviewed the complete P11-06 proposal in draft PR #5, the current `pyproject.toml`, `docs/ARCHITECTURE.md`, and the existing Python tooling baseline. This is a document/design review, not a review of implemented backend code.
- **Agreement:** The single `backend/nexus` package root; one-way API → application → domain dependencies; application-owned ports implemented by infrastructure; composition-root wiring; provider-specific operations isolated under `deployment/`; no speculative empty feature packages; one root `pyproject.toml`/ `uv.lock`; and extending existing Ruff, strict mypy and pytest coverage are appropriate for this project.
- **Conditions before implementation:** (1) Reconcile `docs/ARCHITECTURE.md` so its feature/service inventory is explicitly conceptual scope, not a requirement to create feature packages that the P11-06 proposal defers. (2) When backend modules are introduced, make the `backend` import root explicit and verify pytest, Ruff and mypy all discover/check the intended paths in hosted CI; do not assume adding a Python path automatically includes backend files in every tool. (3) Keep package installation behavior unchanged unless a demonstrated need justifies revisiting `[tool.uv] package = false`. (4) Add an import-boundary test or equivalent enforceable check when enough real modules exist; do not add an abstraction or dependency solely to police empty packages.
- **Alternatives considered:** A root-level `src/` layout was considered. The proposed `backend/nexus` is consistent with the existing backend portability boundary and avoids moving the existing root project/lock configuration. Microservices and speculative feature packages are rejected for this phase.
- **Outcome:** No blocking architectural defect found in the proposal. Conditions are implementation-time/documentation alignment safeguards, not a rejection of the owner-approved structure.
- **Authorization boundary:** This review does not waive the required independent Claude and Gemini reviews, unanimous agreement, or any separate implementation gate. No backend code or directories were created.
- **Related:** [P11-06 proposal](P11-06_MODULAR_STRUCTURE_PROPOSAL.md), [PR #5](https://github.com/UBMPC/nexus/pull/5), [Architecture](ARCHITECTURE.md), Q-009.
