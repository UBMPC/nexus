# P11-06 — Modular Project Structure Proposal

**Status:** Proposed for independent review and owner decision  
**Date:** 2026-12-07  
**Scope:** Phase 1.1 backend structure only. This document does not implement application modules or authorize scope expansion.

## 1. Design goals

- Keep the Phase 1.1 backend understandable and small while allowing the approved BTC intelligence workflow to grow without a rewrite.
- Preserve a provider-neutral application/domain core; isolate host/provider operations under deployment/.
- Enforce clear dependency direction and prevent API, persistence or provider details from leaking into domain rules.
- Build only modules required by the current task. Do not create empty packages for later phases or speculative features.
- Keep the nine-section frontend separate from the backend; non-operational UI areas remain WIP.
- Keep cloud-first development and the existing Python 3.13 / uv / hosted-CI baseline.

## 2. Proposed repository layout

The following is the target shape as tasks introduce real code. It is deliberately not a command to create every directory immediately.

    backend/
      nexus/
        __init__.py
        main.py                 # P11-11 composition root / application entry point
        core/                   # cross-cutting configuration, logging and security
        api/
          v1/                   # versioned FastAPI routes and HTTP schemas
        application/            # use cases, orchestration and application-owned ports
        domain/                 # framework-neutral entities, value objects and rules
        infrastructure/         # concrete persistence and external-system adapters

    tests/
      test_environment.py       # retain current baseline smoke test
      unit/                     # add when first unit tests are introduced
      integration/              # add when a real integration boundary exists

    deployment/                 # provider/host-specific provisioning and operations
    frontend/                   # separate React + TypeScript + Vite application (P11-13)
    docs/

Only backend/nexus/__init__.py and a module needed by an active task should exist at the start of backend implementation. Add main.py with P11-11, API modules with P11-12, configuration with P11-07, logging with P11-10, and persistence adapters with P11-09. Create deployment/ files only as P11-05/P11-15 require them. The frontend root belongs to P11-13, not P11-06.

Do not create speculative packages such as analytics/, signals/, news/, derivatives/, backtesting/, paper_trading/, exchange_execution/, or workers/ before an approved task requires an actual implementation. Their future concepts do not justify empty directories now.

## 3. Responsibility boundaries

| Area | Owns | Must not own |
|---|---|---|
| domain | Framework-independent domain models, invariants and pure rules | FastAPI, SQLAlchemy, provider SDKs, HTTP or environment access |
| application | Use cases, orchestration, transaction intent and ports/interfaces needed by use cases | HTTP request handling, provider-specific behavior or direct infrastructure construction |
| infrastructure | Concrete database/repository adapters and external data/system adapters | Product policy or domain decision rules |
| api/v1 | HTTP routing, request/response schemas, auth dependencies and translation to application calls | SQL queries, persistence-session management or business rules |
| core | Validated runtime configuration and cross-cutting logging/security primitives | Domain-specific workflows |
| main.py | Composition root: build dependencies and expose the ASGI application | Trading logic or provider-specific provisioning |

The application layer owns the interfaces (ports) it needs. Infrastructure implements those interfaces. The composition root wires implementations together. Do not add an abstraction when there is no real boundary or second implementation need.

## 4. Dependency rules

Allowed direction:

    HTTP/API  ───────► Application ───────► Domain
                           ▲
                           │ implements application-owned ports
                    Infrastructure

    Composition root wires API + Application + Infrastructure.

- Domain has no dependency on FastAPI, Pydantic transport schemas, SQLAlchemy, PostgreSQL drivers, exchange SDKs or OVH-specific tooling.
- Application may depend on domain and its own port definitions, not concrete infrastructure adapters.
- Infrastructure may depend on application ports and domain types.
- API depends on application interfaces/use cases; it does not open database sessions or embed market/risk logic.
- Background work, if introduced by an approved task, calls application use cases and does not create a parallel business-logic path.
- No client connects directly to PostgreSQL.

## 5. Import and tooling convention

- Use the explicit backend/nexus package root by adding backend to the test/import path in project tooling; do not rely on the current working directory accidentally exposing modules.
- Keep the root pyproject.toml and uv.lock; do not introduce a second Python project or independent dependency lock.
- When backend code is introduced, extend Ruff and strict mypy coverage to backend/nexus as well as tests, and keep pytest discovering tests under tests/.
- CI remains GitHub-hosted on the existing pinned Python 3.13 toolchain. No owner-device runtime or test execution is required.
- Preserve the existing package = false project behavior unless a reviewed need for an installable wheel arises.

## 6. Portability and security

- No provider SDK or provider-specific CLI in backend/nexus; host/provider operations belong under deployment/.
- Do not place hostnames, IPs, account identifiers, bucket endpoints, heartbeat URLs, credentials, private keys, production data or encryption recovery material in the public repository.
- Use standard PostgreSQL/Alembic and portable interfaces; do not bind domain/application logic to the current VPS provider.
- No production deployment workflow, GitHub production credentials or production environment secrets are authorized by this structure proposal.

## 7. Explicit non-goals

This proposal does not implement market-data ingestion, intelligence, news, derivatives, signal generation, risk execution, backtesting, paper trading, live exchange connectivity, order execution, workers/queues, frontend pages, database schema, monitoring or backup operations. It does not create empty future modules or authorize later-phase work.

## 8. Acceptance criteria for P11-06

1. The proposed layout and dependency direction receive the applicable unanimous ChatGPT/Claude/Gemini design review and separate owner decision/approval.
2. The implemented initial structure contains only package markers and modules required by active Phase 1.1 tasks; no empty future packages.
3. Domain/application/infrastructure/API boundaries are documented and import direction is enforceable through code review and tests as modules are added.
4. Provider-specific provisioning remains outside the backend core.
5. Existing Python 3.13, uv lock, Ruff, strict mypy and hosted pytest CI remain reproducible; backend code is included in static/type checks when introduced.
6. No secrets or private infrastructure identifiers are added.
7. P11-06 is not marked verified or owner-accepted until the structure is implemented, CI evidence is green, and the owner accepts the milestone.

## 9. Review questions

- Does the proposed backend/nexus package root fit the existing backend/ portability boundary better than a root-level src/ layout?
- Are the six boundaries (core, API, application, domain, infrastructure, composition root) appropriately small for Phase 1.1?
- Are any boundaries missing or unnecessarily abstract?
- Can the proposed import/tooling convention be enforced cleanly by the existing hosted CI without adding dependencies?
