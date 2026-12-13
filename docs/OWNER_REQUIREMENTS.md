# Nexus Owner Requirements

Consolidated owner instructions and non-negotiable constraints. This is an index/consolidation, not a replacement for the detailed [Master Blueprint](MASTER_BLUEPRINT_V1.1.md), [Technical Decisions](TECHNICAL_DECISIONS.md) or task-specific specifications.

## Product and market intelligence
1. Build the complete nine-section Nexus Terminal interface from the beginning.
2. Initially make only the BTC trading-intelligence workflow operational; clearly mark other capabilities WIP.
3. Make no fabricated live values, charts, signals, news, backtest results or paper-trading performance.
4. Nexus must be capable of judging markets using chart reading and market structure together with news, macro developments, catalysts, sentiment and relevant cross-market context.
5. Identify valid long and short opportunities; NO TRADE is a valid outcome.
6. No live order execution in Phase 1. Preserve a path to future multi-asset support without implementing later phases prematurely.

## Trading capital and risk
- Allow manual entry and change of the trading account/wallet balance at any time.
- Risk calculations use the explicitly selected trading account's configured capital, not an assumed main wallet.
- Future wallet/exchange balance retrieval may assist but must not silently overwrite the user's manual setting.

## Interface and notifications
- Preserve nine main navigation sections.
- A persistent header bell opens a dedicated Notifications page; Notifications is not a tenth main section.
- Internal critical alerts repeat every 15 minutes while Nexus is operational.
- Notification and email failures must not disable core Nexus operation.

## Recovery, backups and monitoring
- Critical-record RPO target: maximum 15 minutes, conditional on healthy configured recovery infrastructure.
- RTO target: maximum one hour, measured through restore drills and not an unconditional provider-wide guarantee.
- VPS and primary off-VPS object backups use the same cloud provider; do not add a second provider without separate approval.
- Provide configurable periodic reminders for owner exports/downloads to their own computer. These copies supplement, not replace, primary continuous backup/WAL/PITR.
- Better Stack free plan is preferred/selected; accept its available initial/recovery external alert emails if repeats are unavailable. Do not buy a paid plan solely for external repeat alerts or add a second monitoring provider.
- One transactional email relay is allowed in principle, with a reliable free tier preferred and no paid subscription without owner approval. Provider/design must pass applicable review gates.

## Data lifecycle
- Two-stage deletion: 30-day soft-delete recovery.
- Provide a Recently Deleted area with restore and early permanent deletion, explicit confirmation and safeguards.
- Retention is configurable and automatically enforced once configured; no percentage-based pause.
- Give advance warnings and accurate upcoming deletion counts/date ranges.
- Backup retention is independent from live-data deletion and must preserve the minimum usable recovery chain.
- Audit records remain a protected distinct category, not ordinary diagnostic logs.

## Infrastructure, development and repository
- **Current infrastructure fact (correction dated 2026-12-08):** the OVHcloud order was cancelled. The owner purchased a Contabo VPS: 6 vCPU, 12 GB RAM, 100 GB NVMe, Ubuntu 24.04, 300 Mbit/s and two snapshots; EU region, exact datacenter pending verification. Credentials were received, but no server connection, hardening, baseline setup or deployment has occurred. See HIST-20261208-002 and DEC-020.
- Keep Nexus on its own future subdomain, `nexus.ubmpc.com`, separate from the existing `ubmpc.com` company website. The subdomain is not yet created/configured. Notify the owner only when DNS setup is genuinely needed for a prepared deployment.
- Notify the owner separately when a defined task genuinely requires VPS access; do not request VPS connection or DNS creation prematurely.
- Keep the application core provider-neutral and isolate provider/host-specific definitions under `deployment/`.
- Do not introduce a second cloud provider, additional paid service, host or purchase without separate owner approval.
- Nexus is separate from the owner's existing website; do not assume website hosting and Nexus runtime are the same.
- Cloud-first development; do not require installation or runtime/test execution on the owner's Mac.
- GitHub repository is intentionally public to enable Claude access. This is an explicit owner choice.
- Never commit production secrets, credentials, database contents, encryption recovery keys, private infrastructure identifiers or monitoring heartbeat URLs.
- GitHub is the durable project record. Every Nexus discussion/outcome must be documented in readable, organized repository files.
- Keep all owner decisions, rationale, alternatives, changes, approvals, unresolved questions and implementation outcomes retrievable.

## Governance
- Owner is final authority.
- ChatGPT consolidates routine engineering differences; owner should not have to arbitrate minor technical choices.
- Existing unanimous ChatGPT/Claude/Gemini review and separate owner approval gates remain applicable unless the owner explicitly changes them.
- The 2026-12-07 master order bypassed unanimous review only for creating this documentation-record system. It did not authorize unrelated scope expansion or waive other gates.
- Master Approval authorizes only the controlled Phase 1.1 sequence and its stated safeguards; purchases, paid services, additional providers and production deployment requiring separate approval return to the owner.

## Maintenance

When the owner adds, changes or clarifies a requirement, append the event to [PROJECT_HISTORY.md](PROJECT_HISTORY.md), update this file and the relevant decision/specification record, and mark superseded text rather than silently deleting it.

## BTC market-data source hierarchy — owner MOBE order, 2026-12-10
- Hyperliquid BTC-USDC is the authoritative primary market-data source and the sole source used to calculate Nexus BTC trading signals while healthy.
- Binance BTCUSDC feed (same spot/perpetual market type as Hyperliquid; exact type pending owner confirmation) is a fallback feed only, activated when Hyperliquid data is stale, unavailable or invalid. It must not compete with or influence signals while Hyperliquid is healthy.
- Do not substitute Binance BTCUSDT data. Do not silently blend, merge or normalize candles/order-book/trade data across venues as though they were one feed.
- Expose the active venue/instrument and any failover state clearly. Validate Hyperliquid data before switching back after recovery.
- During adapter implementation, verify the exact native Hyperliquid market identifier, contract type, quote/collateral conventions and Binance BTCUSDC feed (same spot/perpetual market type as Hyperliquid; exact type pending owner confirmation) instrument; do not infer symbol equivalence from display names.
- This exact source-hierarchy order uses MOBE to waive unanimous three-AI review within its scope. It does not expand Phase 1 scope, authorize live order execution or production deployment.


## MOBE master order — complete initial BTC system (2026-12-10)
- Proceed with the end-to-end BTC trading-intelligence system without pausing for routine milestones or unanimous three-AI review within this scope.
- Required outcome: a genuinely integrated and tested BTC system, not merely a chart or data connector. Scope includes backend/configuration, market-data ingestion and validation, persistence, analysis/regime/market-structure, signal lifecycle and invalidation, independent risk veto, authenticated API, frontend integration, operational health and staging verification.
- Hyperliquid BTC-USDC is authoritative for primary data and signals while healthy. Binance BTCUSDC is fallback-only; use the same spot/perpetual market type as Hyperliquid, pending confirmation of the owner's actual instrument during Hyperliquid stale/unavailable/invalid states. No BTCUSDT substitution or silent blending; explicit provenance and failback validation required.
- Retain no-live-order-execution/no-production-trading boundary; no fabricated data; no secrets in public GitHub; no new providers/paid services; no unrelated asset classes or scope expansion; preserve portability and all data/risk integrity safeguards.


## Quantitative BTC signal quality — 2026-12-10
- The BTC signal engine must be treated as a quantitative research and validation system, not a simple indicator-trigger generator. See [BTC Signal Engine Research Specification](BTC_SIGNAL_ENGINE_RESEARCH_SPEC.md).
- A heuristic score must never be presented as a win probability or evidence of profitability. Signals remain experimental until chronological backtesting, realistic costs, walk-forward and untouched holdout validation, uncertainty reporting and paper-forward checks support a defensible edge. NO TRADE is a valid outcome.
- Claude and Gemini independent adversarial reviews are expected once the implementation and reproducible evidence package are ready. No live orders or production trading are authorized by this requirement.



## Product purpose and quantitative research clarification — 2026-12-13
- UBMPC Nexus is a cloud-first, venue-agnostic, multi-asset trading-intelligence and control platform; Nexus Terminal is its main interface. It is not an exchange. BTC is the first operational instrument, not a permanent BTC-only limitation.
- Intended intelligence combines technical/chart and market-structure analysis with news, macro, catalysts, sentiment and cross-market context; ranks LONG, SHORT or NO TRADE; applies independent risk controls; and records predictions/outcomes for quantitative evaluation and improvement.
- The current research is conventional **quantitative financial/trading research**, not quantum-computing research. PR #7's replay/portfolio development is a classical Python research foundation for causal historical replay, dynamic equity, risk sizing, simulated execution assumptions and drawdown analysis. It is not the entire Nexus product and does not prove profitability.
- Quantum computing is not part of the currently approved implementation scope. Any future quantum-computing research requires a separately defined and authorized scope; do not silently add it to the current BTC build.
- This clarification records the existing product direction and current scope; it does not grant new implementation, production deployment or live-trading approval.

## Comprehensive and event-aware market intelligence — owner clarification, 2026-12-13
- Nexus must be a strong, integrated trading-analysis and intelligence system—not merely a chart viewer, indicator trigger or backtesting tool.
- Analyse charts and technical structure together with market structure, liquidity/order flow, derivatives conditions, relevant macroeconomic and cross-market data, sentiment, catalysts and global news that can materially affect crypto markets.
- Detect important breaking developments promptly, including credible security research/disclosures, protocol or cryptographic vulnerabilities, exchange/custody incidents, regulatory actions, major institutional/ETF developments, central-bank/economic announcements and geopolitical events.
- For material news, establish source identity, publication/update time, corroboration and confidence; distinguish confirmed facts from allegations, speculation, outdated reports and sensational framing. Preserve source links and timestamps for auditability.
- Assess the event's plausible mechanism and relevance to Bitcoin/crypto, affected assets/venues, likely time horizon and uncertainty; compare the event with observed market reaction (price, volume, volatility, liquidity, spreads/order flow and derivatives data where available).
- Incorporate event intelligence into the same evidence-based decision process as chart/market analysis. Do not trade a headline in isolation or assume that every headline is true or market-moving.
- Signals must explain the evidence and opposing evidence, source freshness, catalyst context, conditions that would invalidate the thesis, entry/exit logic and risk. LONG, SHORT and NO TRADE remain valid outcomes; withholding a signal is preferable when evidence is weak, stale, contradictory or unverified.
- Prioritize timely detection and reliable analysis, but do not promise instant detection of every event, prediction certainty or profitable outcomes. Data/provider limits and processing latency must be visible.
- This clarifies the existing owner requirement for news/catalysts and the MOBE-authorized initial BTC intelligence scope; it does not authorize a new provider, paid service, additional asset, live order execution or production trading. Existing approval boundaries remain binding.
