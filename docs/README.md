# Nexus Documentation Guide

This folder is the durable project memory and documentation library. Use this page to find the right record; use [AI_HANDOFF.md](AI_HANDOFF.md) when joining or resuming work.

## Project memory and governance

| Document | Use it for |
|---|---|
| [AI_HANDOFF.md](AI_HANDOFF.md) | Current project snapshot, constraints, next actions and instructions for any AI/collaborator |
| [PROJECT_RECORDS.md](PROJECT_RECORDS.md) | Canonical recordkeeping rules, status definitions and authority |
| [PROJECT_HISTORY.md](PROJECT_HISTORY.md) | Chronological discussion outcomes, corrections, changes and implementation evidence |
| [DECISION_REGISTER.md](DECISION_REGISTER.md) | Settled owner decisions and their scope |
| [OWNER_REQUIREMENTS.md](OWNER_REQUIREMENTS.md) | Consolidated owner requirements and constraints |
| [APPROVAL_REGISTER.md](APPROVAL_REGISTER.md) | AI reviews, owner approvals, implementation authorizations and acceptance |
| [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) | Pending questions, blockers, dependencies and decision gates |
| [TASK_BOARD.md](TASK_BOARD.md) | Phase 1.1 tasks, statuses and acceptance evidence |

## Product and engineering specifications

| Document | Use it for |
|---|---|
| [MASTER_BLUEPRINT_V1.1.md](MASTER_BLUEPRINT_V1.1.md) | Operative consolidated product, architecture, scope and acceptance specification |
| [MASTER_BLUEPRINT_V1.0.md](MASTER_BLUEPRINT_V1.0.md) | Preserved incomplete historical archive; not the operative specification |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | Detailed technical resolutions and implementation constraints |
| [DEVELOPMENT_ENVIRONMENT.md](DEVELOPMENT_ENVIRONMENT.md) | Cloud-first development environment and workflow |
| [Testing Guide](TESTING_GUIDE.md) | Verification approach and evidence expectations, if present in this branch |
| [Frontend Accessibility and Responsive Review](FRONTEND_ACCESSIBILITY_AUDIT.md) | P11-13 source-level accessibility, responsive, contrast findings and outstanding browser/device acceptance checks |
| [Frontend Manual Acceptance Guide](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md) | Repeatable browser zoom, visual, keyboard, screen-reader, touch-device, rendered-contrast and cross-browser checks |
| [Frontend VPS Preview Plan](FRONTEND_VPS_PREVIEW_PLAN.md) | Historical private-preview plan; superseded by the public staging deployment |
| [VPS Staging Deployment](VPS_STAGING_DEPLOYMENT.md) | Actual public frontend-only staging configuration, verification evidence, boundaries and redeployment procedure |
| [API Contract](API_CONTRACT.md) | API definitions and conventions, if present in this branch |
| [Data Dictionary](DATA_DICTIONARY.md) | Data entities and field definitions, if present in this branch |

Other architecture, deployment, data-management and roadmap documents remain linked from the operative blueprint and task board. Do not infer that a document or feature exists merely because it is listed as a future documentation target; verify the file in the repository.

## Which document wins?

- Explicit latest owner decisions govern owner choices.
- The operative V1.1 blueprint governs consolidated product scope, subject to later explicit owner decisions.
- Decision, approval and open-question registers identify authority and pending gates.
- Task Board and PR/CI evidence govern implementation status.
- If documents conflict, record the discrepancy in Project History and Open Questions, then reconcile it transparently. Do not silently pick one or erase history.

## Update rule

For every material Nexus discussion or outcome, update the relevant records together: History plus the applicable Decision, Requirement, Approval, Open Question and/or Task Board entry. Preserve superseded records and cross-link corrections. Never record a proposal as an approval or a code commit as owner acceptance.
