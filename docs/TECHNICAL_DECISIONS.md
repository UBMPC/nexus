# Technical Decisions Register

This register records settled owner decisions and consolidated technical resolutions. Do not reopen settled matters absent a material new fact or failed staging test.

| ID | Decision | Status / notes |
|---|---|---|
| TD-001 | Complete nine-section Nexus Terminal shell from the beginning; only BTC workflow operational initially | Binding |
| TD-002 | Nine main sections; Notifications page via persistent header bell, not tenth section | Owner-selected |
| TD-003 | VPS/cloud-first; browser/device is not the always-on runtime | Binding |
| TD-004 | PostgreSQL from Day 1; Alembic migrations | Consolidated architecture |
| TD-005 | Explicit active trading wallet/account balance, manually editable at any time; future auto-fetch cannot remove override | Owner-selected |
| TD-006 | Critical-record RPO target ≤15 minutes | Owner-selected target; conditional, not unconditional |
| TD-007 | WAL heartbeat: fixed UPSERT every 5m; archive_timeout 300s; checker every 2m; freshness threshold 8m pending staging validation | Settled technical reconciliation |
| TD-008 | Better Stack free plan; accept initial/recovery emails if free tier cannot repeat external alerts; no paid upgrade/second monitor | Owner-selected |
| TD-009 | Internal CRITICAL alerts repeat every 15m while operational | Owner-selected |
| TD-010 | One transactional email relay allowed; free tier preferred; no paid plan without approval | Owner-selected constraint |
| TD-011 | Manual backup reminder is completion-based, interval user-configurable; downtime consolidated to one overdue WARNING | Owner-selected |
| TD-012 | Soft-deleted records recoverable for 30 days; Recently Deleted permits restore and confirmed early permanent deletion | Owner-selected |
| TD-013 | Retention unconfigured = Not Yet Set; no automatic deletion until configured; FOREVER allowed | Owner-selected |
| TD-014 | Scheduled retention deletion has no percentage-based pause; provide advance warning and counts/date ranges | Owner-selected |
| TD-015 | Audit excluded from automatic deletion; protected override + second confirmation + tombstone | Owner-selected |
| TD-016 | Backup retention independent from live-data deletion and fully configurable, while preserving minimum recovery chain | Owner-selected |
| TD-017 | Export-before-delete requires reread and row/schema/checksum/manifest verification; failure aborts batch | Consolidated safeguard |
| TD-018 | Chrony sole clock discipliner; multiple independent time sources and consistent leap policy | Settled technical direction; exact sources verified at setup |
| TD-019 | Same cloud provider for VPS and off-VPS object backup; no second cloud provider | Owner constraint |
| TD-020 | Client-side backup encryption; keys held outside VPS/provider; key recovery tested | Consolidated safeguard |
| TD-021 | Backup isolation: separate project/account boundary where available without extra subscription; object-lock verified; strongest fallback documented if unavailable | Claude condition incorporated |
| TD-022 | No live order execution in Phase 1 | Binding scope boundary |
| TD-023 | Unanimous ChatGPT/Claude/Gemini review for material design agreement plus separate owner Master Approval | Governance |
| TD-024 | No unnecessary repeated owner debates; ChatGPT reconciles routine technical differences using docs/tests | Owner instruction |

### Pending verification, not owner decisions
- Exact VPS provider, region, size and price.
- Object-lock availability and backup storage pricing.
- Better Stack free-tier exact feature limits.
- Email relay selection.
- Chrony/NTP source list and leap policy.
- Exact RTO is a planning target, not represented here as a confirmed owner guarantee.
- Exact exchange/contract market-data source is not yet fixed.
