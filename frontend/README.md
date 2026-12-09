# Nexus Terminal frontend

React + TypeScript + Vite implementation of Phase 1.1 task P11-13.

## Run

```sh
npm install
npm run dev
```

## Build

```sh
npm run build
```

## Scope and safety

- Implements the nine approved main navigation sections.
- The persistent header notification control opens a separate Notifications page; it is not a tenth navigation section.
- Only the BTC workspace is identified as the initial operational priority. This shell does not connect a market feed or claim BTC functionality is operational.
- All other sections are explicit non-operational placeholders.
- No simulated market prices, charts, news, signals, backtest results or paper-trading performance are included.
- No API, authentication, persistence, trading or production deployment integration is implemented by this UI shell.

## VPS staging deployment

The frontend-only staging site is served at **https://nexus.ubmpc.com** by Nginx on the Contabo VPS. The automatic publication workflow is documented in [the VPS staging deployment record](../docs/VPS_STAGING_DEPLOYMENT.md).

After its one-time SSH account/key and GitHub settings are configured, pushes that change `frontend/**` on `feat/p11-13-frontend-shell` automatically publish to staging **only after** the existing frontend tests, type-check, production build and Playwright/Chromium browser checks pass. A separate deployment job receives only the built artifact and SSH credentials; build/test steps never receive the deployment key. Pull-request events, `main` pushes and documentation-only changes do not deploy. Deployment can be disabled by setting the repository variable `NEXUS_STAGING_DEPLOY_ENABLED` to anything other than `true`.

This staging deployment does not make backend, BTC data, signals, database, paper trading or live trading operational. It does not constitute PR approval, merge authorization, P11-13 acceptance or production deployment.
