# API Specification — Initial Foundation

This document defines API boundaries for Phase 1.1. It does not claim endpoints are implemented. Exact paths and schemas are finalized alongside implementation and recorded here before client integration.

## API conventions
- Prefix: `/api/v1`.
- JSON request/response bodies, Pydantic validation.
- UTC timestamps in ISO 8601.
- Explicit error envelope with stable machine-readable code, safe message and request/correlation ID.
- Authentication and authorization required for private operational endpoints.
- Health endpoints expose status without leaking secrets or internal credentials.
- Never return provider credentials, private keys, environment values or sensitive stack traces.

## Foundation endpoint groups (planned)
| Group | Purpose | Phase 1.1 status |
|---|---|---|
| `/health/live` | Process liveness | Planned |
| `/health/ready` | Dependency readiness | Planned |
| `/system/status` | Safe system health/time/data status | Planned |
| `/instruments` | Instrument catalogue and metadata | Planned |
| `/settings` | Authorized operational settings | Planned |
| `/notifications` | Notification list/state/ack/read actions | Contract to be refined |
| `/data-management` | DMC policy/status, export manifests and deletion workflow foundations | Planned / future contract to be refined; not implemented |
| `/backup-reminders` | User-configurable completion-based backup-export reminder settings/status | Planned / future contract to be refined; not implemented |
| `/risk/account` | Selected account's configured trading capital, distinct from connected wallet actual balance; manual override | Contract to be refined |
| `/docs` | API schema in non-production or protected access | Deployment policy required |

## Domain contracts
- Instrument identifiers are structured and provider/exchange aware; symbols alone are not globally unique.
- Risk sizing uses explicitly selected configured trading capital, which is distinct from a connected wallet's observed actual balance. A wallet balance update must not silently change configured trading capital. Manual entry/override remains available; changes identify the selected account and record audit metadata.
- Notification read/acknowledgement never resolves an incident; only verified recovery does.
- WIP UI pages must not call unavailable future endpoints or show fabricated data. Phase 1.1 pages must not call `/data-management` or `/backup-reminders`; they may show only clearly labelled WIP states.
- No endpoint for placing real exchange orders is in Phase 1.

## Implementation gate
Before API integration, publish exact schemas, status/error semantics, auth policy and tests. This document is a design contract, not evidence of implementation.
