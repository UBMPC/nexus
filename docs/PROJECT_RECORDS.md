# Nexus Project Records — Canonical Index

**Project:** UBMPC Nexus  
**Product interface:** Nexus Terminal  
**Owner:** UBMPC  
**Established:** 2026-12-07  
**Purpose:** Durable, readable, searchable project memory.

## Governing rule

Every Nexus-related discussion that produces a requirement, preference, proposal, correction, decision, rejection, approval, unresolved question, change or implementation outcome must be recorded in this repository. This includes small operational choices as well as major architecture decisions. Chat history and assistant memory are not the source of truth.

Record the substance and outcome in concise, human-readable form; do not dump unstructured transcripts. Preserve enough context to reconstruct what was discussed, why an outcome was reached, who/what authorized it, and what happened next.

## Record types and status

Use explicit status labels:
- **Discussed** — considered; no decision implied.
- **Proposed** — recommendation awaiting review or owner decision.
- **Agreed** — technical/design agreement; not necessarily owner authorization.
- **Owner-decided** — explicit owner choice.
- **Approved** — required authorization granted, with scope recorded.
- **Rejected** — considered and declined; retain rationale.
- **Superseded** — replaced by a later decision; retain the old entry and link the replacement.
- **Implemented** — change exists in the repository/runtime; cite commit/PR/evidence.
- **Verified** — acceptance evidence passed.
- **Owner-accepted** — owner explicitly accepted the milestone.
- **Open/Blocked** — unresolved or waiting on a dependency.

Never treat discussion as approval, approval as implementation, or implementation as verification. Never silently erase or rewrite history. Correct factual errors with a dated correction entry and cross-reference.

## Where records live

| Record | Purpose |
|---|---|
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | Chronological discussions, corrections, changes and outcomes |
| [AI_HANDOFF.md](AI_HANDOFF.md) | Current-state handoff for any AI or collaborator |
| [README.md](README.md) | Navigation guide for the documentation library |
| [DECISION_REGISTER.md](DECISION_REGISTER.md) | Index of owner and technical decisions, including rationale and status |
| [OWNER_REQUIREMENTS.md](OWNER_REQUIREMENTS.md) | Consolidated owner requirements, preferences and constraints |
| [APPROVAL_REGISTER.md](APPROVAL_REGISTER.md) | AI reviews, owner approvals, authorization scope and evidence |
| [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) | Unresolved questions, dependencies and decision gates |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | Existing detailed technical decision register |
| [TASK_BOARD.md](TASK_BOARD.md) | Milestone/task status and acceptance evidence |
| [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md) | Operative consolidated product and scope specification |

## Required workflow

1. Before proposing or changing Nexus work, inspect the relevant records and current task/PR state.
2. Add a history entry for each material discussion outcome, owner correction, decision, review, approval, rejection, blocker, implementation and verification.
3. Add or update the corresponding requirement/decision/approval/open-question entry. Link related records; avoid contradictory duplicate specifications.
4. Update the task board only when status evidence supports it. Record the evidence and owner acceptance separately.
5. For repository changes, record the PR and commit. For runtime changes, record environment-safe evidence without exposing secrets or sensitive infrastructure identifiers.
6. When a decision changes, mark the prior entry **Superseded**, preserve it, and link the new entry.
7. At each milestone close, reconcile the history, decision, approval, open-question and task records.

## Entry format

Use a stable ID (for example `HIST-YYYYMMDD-###`, `DEC-###`, `REQ-###`, `APR-###`, `Q-###`) and include:
- Date (UTC where possible)
- Topic
- Type and status
- Discussion summary and relevant alternatives
- Exact outcome / owner instruction
- Rationale and consequences
- Authorization and scope, if applicable
- Links to related records, PRs, commits or evidence

## Completeness and retrospective limits

This system begins on 2026-12-07. Initial entries are a retrospective consolidation of project information currently available in the operative blueprint, existing documentation, repository history and retrievable project context. They are not claimed to be verbatim or exhaustive transcripts of every earlier chat. From establishment onward, the workflow above applies to every Nexus discussion and outcome.

## Public-repository safety

The repository is intentionally public to enable independent collaborator review. Record project decisions and non-sensitive technical rationale, but never publish passwords, tokens, private keys, production secrets, database contents, encryption recovery keys, personal secrets, private hostnames/IPs, bucket endpoints, account identifiers, monitoring heartbeat URLs or other exploitable infrastructure details. Refer to sensitive material by a non-revealing label and keep it in its approved secure location.

## Authority and conflict handling

The owner is the final authority. Existing review and approval gates remain in force unless the owner explicitly changes them. Record any such change with its exact scope; do not infer a general waiver from a one-time instruction. The operative blueprint and latest explicit owner decisions govern scope. If sources conflict, document the discrepancy and seek resolution rather than silently choosing.
