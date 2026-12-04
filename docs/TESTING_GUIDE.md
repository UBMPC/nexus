# Testing and Verification Guide

## Rules
- Tests must be repeatable and evidence-based. Never fabricate test results.
- Development/staging tests must not mutate production.
- Every implemented feature requires unit and integration coverage appropriate to risk.
- Record date, commit, environment, command, result, failures and follow-up.
- A passed unit test does not substitute for restore, security, time or failure-mode testing.

## Test layers
1. Static checks, formatting, typing and dependency/security checks.
2. Backend unit tests (configuration, validation, domain logic, risk invariants).
3. API contract/authentication/authorization tests.
4. Frontend component/navigation/WIP-boundary tests.
5. Database migration, constraints and transaction tests.
6. Integration tests with deterministic fixtures; no fabricated results presented as live market data.
7. Staging end-to-end tests.
8. Backup, recovery, clock, monitoring and fault-injection tests.

## Required safety tests
- Stale/disconnected/gapped/out-of-order market data suppresses dependent actionable signals.
- Untrusted clock suppresses actionable signals.
- Risk engine veto cannot be bypassed; missing account balance/risk inputs reject actionability.
- Manual selected-account balance updates are audited and used in risk calculations.
- WIP pages do not consume live operational feeds or display fake metrics.
- Read/acknowledge does not resolve a notification; verified recovery resolves it; recurrence creates a new incident.
- Export-before-delete aborts on mismatch or any verification failure.
- Recently Deleted restore and early permanent deletion enforce permissions, confirmation and tombstone rules.
- Retention remains inactive when policy is Not Yet Set.
- Backup retention preserves minimum usable recovery chain.
- Base backup + WAL restore and encryption-key recovery are tested.
- WAL idle/busy heartbeat, archive failure, silent stall, permissions, disk pressure and VPS outage scenarios are tested.
- Chrony source loss, offset/dispersion thresholds and leap-policy compatibility are tested.
- Staging deployment, service restart, rollback and recovery are tested.

## Acceptance evidence template
For each test: ID, requirement, environment, commit SHA, test command/procedure, expected result, observed result, pass/fail, log/artifact reference, date, reviewer. A task remains unverified until evidence is attached and reviewed.
