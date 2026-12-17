# UBMPC Nexus Terminal

Nexus is UBMPC's cloud-first market-intelligence platform. The product interface is the **Nexus Terminal**.

> **Project memory lives in this repository.** ChatGPT memory and chat history are not authoritative. Every material discussion, requirement, decision, approval, unresolved question, change and implementation outcome must be recorded in the linked project records.

## Current project status — 2026-12-10

- **Phase:** 1.1 foundation.
- **Current active work:** P11-13 frontend shell remains in draft PR [#6](https://github.com/UBMPC/nexus/pull/6); the MOBE-authorized BTC intelligence build is in draft PR [#7](https://github.com/UBMPC/nexus/pull/7), branch `feat/btc-intelligence-core`, based on the frontend branch.
- **Frontend:** React + TypeScript + Vite shell with nine main sections, a separate Notifications page, WIP placeholders, BTC no-fabrication states, seventeen Vitest/React Testing Library tests, and Playwright/Chromium browser automation. Mobile navigation has a modal drawer with focus containment/restoration, background isolation and scroll locking; visible keyboard focus indicators are immediate 2px outlines. See the accessibility audit for completed automated evidence and outstanding real-world checks.
- **Verification:** Latest live PR #6 head `0ed91abb2481c4cfd57e07f722cb8b1eaa021ece` passed [Frontend CI #125](https://github.com/UBMPC/nexus/actions/runs/48330159053) and [Python CI #191](https://github.com/UBMPC/nexus/actions/runs/48330159263). Frontend CI completed all seventeen UI tests, TypeScript check, Vite production build, Playwright installation and Chromium responsive/keyboard checks; Python CI completed lock verification, lint, formatting, strict typing, environment smoke tests and dependency audit. These automated checks do not replace manual browser zoom, screen-reader, real-device touch or comprehensive rendered-state contrast review; see the [manual acceptance guide](docs/FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md).
- **Live chart preview:** The Markets section now mounts a direct Hyperliquid BTC perpetual candle chart independently of backend readiness. It requests native historical candles and subscribes to the native candle WebSocket for 1m/5m/15m intervals, with visible connection/freshness diagnostics and no Binance mixing. This is an early comparison surface, not yet verified for exact parity/timing against the Hyperliquid website; browser CORS/connectivity, candle boundary alignment, forming-candle behavior and reconnect recovery still require live staging acceptance.
- **BTC system build:** Backend foundations now exist in PR #7: Hyperliquid BTC perpetual and Binance USD-M BTCUSDC perpetual adapters, source failover, candle/order-book validation, PostgreSQL persistence/migration, preliminary multi-timeframe indicators/signals, fail-closed risk gate and authenticated API. Automated verification now passes: Python CI verified migrations/schema on PostgreSQL and 22 tests; Frontend CI verified UI tests, production build, Chromium responsive/keyboard checks and production login. VPS/live-feed end-to-end verification remains outstanding. The owner has confirmed BTCUSDC perpetual futures (not spot); Q-005 is resolved. Real exchange and failover verification remains outstanding. This is not yet an operational BTC system.
- **VPS/staging:** Contabo VPS is connected through Tabby. Ubuntu 24.04.5 LTS baseline was inspected; Nginx is installed and active. The React/Vite frontend was built on the VPS and is served as static files from `/opt/nexus/frontend/dist`.
- **Public staging URL:** `https://nexus.ubmpc.com` is configured in Spaceship DNS and served by Nginx with a Let's Encrypt certificate. HTTPS, JavaScript and CSS endpoints returned HTTP 200; `certbot renew --dry-run` succeeded. This is a public **frontend-only staging preview**, not production.
- **Staging publication:** GitHub Actions automatic frontend-only deployment is enabled and verified. [Frontend run #160](https://github.com/UBMPC/nexus/actions/runs/48417575656) passed the full CI/browser checks and the separate `deploy-staging` job successfully published to `https://nexus.ubmpc.com`. The dedicated non-root SSH account, pinned host key and repository settings are configured. This still deploys only static frontend files; backend/API deployment remains outstanding. See [VPS staging deployment](docs/VPS_STAGING_DEPLOYMENT.md).
- **Not operational yet:** CI/PostgreSQL integration is verified, but no VPS PostgreSQL/backend deployment, real exchange feed, live failover, paper trading or sustained end-to-end staging operation is verified. No live order execution or production trading is authorized. PR #6 remains separately governed; staging deployment does not merge or accept it.
- **Governance:** The owner’s 2026-12-10 MOBE order authorizes the initial BTC intelligence system scope in PR #7 without routine milestone pauses or unanimous three-AI review. It does not authorize live orders, production trading, new providers/paid services or unrelated scope. PR #6 remains separate and unmerged.

## Start here

1. **[AI / collaborator handoff](docs/AI_HANDOFF.md)** — current facts, workflow, constraints and what to do next.
2. **[Documentation index](docs/README.md)** — map of the project records and technical documents.
3. **[Canonical project records](docs/PROJECT_RECORDS.md)** — rules for preserving project memory and decisions.
4. **[Task Board](docs/TASK_BOARD.md)** — actual task status and acceptance evidence.
5. **[Project History](docs/PROJECT_HISTORY.md)** — chronological discussions, corrections and outcomes.
6. **[Frontend Accessibility and Responsive Review](docs/FRONTEND_ACCESSIBILITY_AUDIT.md)** — P11-13 source-level findings, contrast calculations and outstanding browser/device acceptance checklist.
7. **[Decision Register](docs/DECISION_REGISTER.md)** — settled decisions and their authority.
8. **[Open Questions](docs/OPEN_QUESTIONS.md)** — pending decisions, blockers and dependencies.
9. **[Approval Register](docs/APPROVAL_REGISTER.md)** — reviews, owner approvals and exact authorization scope.
10. **[Owner Requirements](docs/OWNER_REQUIREMENTS.md)** — consolidated owner instructions.
11. **[Master Blueprint v1.1](docs/MASTER_BLUEPRINT_V1.1.md)** — operative product and scope specification.

## Product scope

The complete nine-section Nexus Terminal interface is built from the beginning. Only the initial BTC trading-intelligence workflow is intended to become operational first. Other sections and capabilities must remain explicitly labelled Work in Progress until implemented and verified. Phase 1 does not authorize live order execution.

## Governance and public-repository safety

The repository is intentionally public for collaborator review. Never commit passwords, tokens, private keys, production secrets, database contents, encryption recovery keys, private infrastructure identifiers or monitoring heartbeat URLs. Owner decisions, technical review, unanimous agreement and separate implementation authorization are distinct gates; consult the approval register before acting.

## Historical blueprint

[Master Blueprint v1.0](docs/MASTER_BLUEPRINT_V1.0.md) is preserved as an incomplete historical archive and ends mid-sentence in Section 16 at “The mi”. [V1.1](docs/MASTER_BLUEPRINT_V1.1.md) is the operative consolidated specification.


> **Staging deployment note (2026-12-10):** The frontend workflow now permits verified static-frontend deployment from `feat/btc-intelligence-core` as well as `feat/p11-13-frontend-shell`. This publishes only the frontend build after all frontend checks pass; it does not deploy or activate the BTC backend. The public chart preview is deployed at `https://nexus.ubmpc.com`; run #48439845886 passed build, browser checks, SSH deployment and the HTTPS endpoint check. Manual candle parity/timing comparison remains outstanding.


> **Public chart preview (2026-12-10):** The deployed sign-in screen includes a read-only **VIEW PUBLIC BTC CHART PREVIEW** route so the Hyperliquid BTC perpetual chart can be inspected without an access key. Automated browser verification confirmed that the preview opens and returns to sign-in. The private Nexus workspace remains behind authentication; no access key has been issued or configured because the backend auth service is not yet deployed. This does not expose private workspace functions or enable trading. Live chart parity/timing still requires manual comparison against Hyperliquid.


### Interactive Hyperliquid chart

The public BTC chart preview now includes native Hyperliquid candle intervals from 1m through 1M, drag-to-pan, wheel-to-zoom, crosshair with candle OHLC readout, UTC time labels, price axis and reset-view controls. The chart remains read-only and Hyperliquid-only. Automated build/browser verification is pending for this revision; visual parity and historical-navigation depth remain to be manually checked.

## Latest BTC implementation update — 2026-12-10

- **Interactive chart:** The public comparison chart now supports Hyperliquid-native intervals 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 8h, 12h, 1d, 3d, 1w and 1M; drag-to-pan, wheel zoom, crosshair with candle OHLC readout, UTC time/price axes and reset view. Browser CI verifies interval selection, wheel interaction and reset. The chart remains Hyperliquid-only; no Binance blending/fallback is used in this preview. Manual parity with the Hyperliquid website and deeper history beyond the currently loaded 500 candles remain acceptance checks.
- **Paper trading:** Implemented simulated trade persistence and lifecycle, account-scoped performance summary, authenticated GET /api/v1/paper-trading, and the Performance workspace. Only risk-approved ACTIVE signals open simulations; one open/suspended position per account. Completed 1m candles drive stop-loss/TP1 exits, with stop priority when both levels are hit in one candle. Venue changes or total feed loss suspend trades; a trade is evaluated only with its original venue's candles. Gross PnL excludes fees, funding and slippage. No real orders are sent.
- **Database:** Added migration 0002_paper_trading and paper_trades table with account, venue, signal, levels, size, lifecycle and gross-PnL fields.
- **Verification:** Python CI #745 on commit 18d718a07688f96075b8b80f7d0bfbd3b6504ca6 passed PostgreSQL migrations/schema checks, Ruff lint/format, strict mypy, 33 pytest tests and pip-audit (no known vulnerabilities). Frontend CI #344 passed tests, type-check/build and Playwright browser checks. These were PR checks; staging deployment of the newest chart/performance UI remains pending a current-head push deployment.
- **Still not operationally accepted:** Backend services have not yet been deployed to staging or soak-tested against live Hyperliquid/Binance feeds. Signal quality, exchange failover/failback, paper-trade behavior under live conditions, and chart price/timestamp parity require live acceptance. No live trading execution is implemented or authorized.


### Official Nexus logo integration — 2026-12-10
- Added the owner-supplied transparent Nexus logo as `frontend/public/nexus-logo.webp` (optimized 256×256 WebP, preserving transparency).
- Replaced the placeholder “N” brand tile with the official mark in the authenticated sidebar, sign-in screen and public Hyperliquid chart header.
- Updated the browser favicon to use the same logo. No other visual theme or trading functionality was changed.
- Implementation commits: `f00fbf7cb96f905428b48b2dcd11e128587a1fcf` (asset, app, styles, favicon), `27d9fe41a79a707d04f7aab48cf6478a8ff6c14c` (public chart header). CI and staging deployment verification pending.

### Owner's exact Nexus logo — corrected asset, 2026-12-10
The previous generated/approximate logo asset was removed and must not be reused. The canonical brand asset is now `frontend/public/nexus-logo.png`, sourced directly from the owner's uploaded `Untitled Design (85)(1).webp`. It preserves the supplied artwork (gold left candlestick forms, teal right candlestick forms, central white crossing swoosh) and transparent background; it is a 512×512 optimized PNG for app use. Sidebar, sign-in page, public chart header and favicon all reference `/nexus-logo.png`. Do not substitute, redraw, search for, or generate another logo. Commit: `320de1ee346cc16d87fef9963d3ee52c51fae1c2`.

### Canonical logo switched to owner's original GitHub upload — 2026-12-10
- Canonical asset: `frontend/public/Untitled Design (86).png` (Git blob `7776a09026f78c913678b1e7a28fb87b9a96dd3c`). This is the exact PNG uploaded by the owner; it is served directly, not re-encoded, recoloured, resized, or recompressed.
- Sidebar, sign-in branding, public chart header and browser favicon now reference that exact asset. The prior processed `frontend/public/nexus-logo.png` was removed from the branch.
- Do not substitute or process this logo. Keep the original uploaded file as the single canonical brand asset.
- Integration commit: `e3c0394e81abbb054fcd9f90dfbf58c3986042b3`. CI and staging deployment verification pending.


### Historical BTC research data coverage
The authenticated API now includes `GET /api/v1/backtesting/coverage`, which reports whether a requested single-venue interval has complete one-minute candles, enough production-indicator warm-up, valid timestamped order-book observations, rejects cross-venue book records, and reports fresh-book coverage at candidate replay boundaries. It is a data-readiness report, not a profitability or strategy-validation result. Hyperliquid and Binance USDⓈ-M BTCUSDC coverage remain source-isolated.


## Latest BTC engineering update — 2026-12-13

- The historical coverage API tests now use a direct ASGI harness rather than Starlette TestClient, avoiding an undeclared httpx2 dependency.
- The Hyperliquid-only chart now closes a WebSocket whose candle stream is stale for more than 15 seconds, including the case where the socket opens but no valid candle arrives, so its reconnect/backoff logic can recover.
- Latest Python and Frontend CI checks are pending on the current PR head. This remains an in-progress BTC build, not an operational or profitability-validated trading system.


### Compounded portfolio replay — 2026-12-13

Historical BTC replay now has sequential portfolio accounting in addition to the original basis-point trade statistics. Position sizing compounds from current equity and uses the actual simulated fill, stop distance, risk fraction and maximum notional fraction. The API reports per-trade PnL/equity and portfolio return/percentage drawdown. This is still a research simulator—not a full derivatives margin/liquidation/funding/market-impact model and not evidence of profitability. Latest CI remains pending.


Replay risk consistency: Each subsequent historical signal is now risk-checked against the simulated account equity after prior completed trade PnL, rather than reusing the initial balance. This aligns replay risk approvals with compounded position sizing. The regression test verifies declining equity is passed into later risk checks.


Portfolio drawdown currently reflects closed-trade realized equity only; it excludes intratrade unrealized adverse excursion and liquidation/margin risk.



## What Nexus is being built to do

UBMPC Nexus is a cloud-first, venue-agnostic, multi-asset trading-intelligence and control platform; Nexus Terminal is its main interface. It is not an exchange. BTC is the first operational instrument, not a permanent BTC-only restriction. The intended intelligence combines chart/technical and market-structure analysis with catalysts, news, macro, sentiment and cross-market context; evaluates and ranks LONG, SHORT or NO TRADE opportunities; applies independent risk controls; and records predictions and outcomes for quantitative evaluation and improvement. Any future venue-connected execution remains subject to explicit authorization and the product's staged testing boundaries.

### Quantitative research is not quantum computing

The current BTC research work is conventional quantitative financial/trading research implemented with ordinary software and statistical/algorithmic methods. PR #7's current historical replay and portfolio work is a classical Python foundation for testing causal signal decisions, sequential trades, dynamic equity, risk sizing, simulated execution assumptions and drawdown. It is not quantum-computing research, is not the entire Nexus product, and does not establish profitability. Quantum-computing research is not in the currently approved implementation scope; any future proposal would require a separate scope and authorization decision.
