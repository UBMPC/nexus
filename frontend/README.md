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

The current frontend-only staging site is served at **https://nexus.ubmpc.com** by Nginx on the Contabo VPS. Nginx serves the Vite build output at `/opt/nexus/frontend/dist`; HTTPS is provided by Let's Encrypt.

To publish a frontend change after it has been committed/pulled onto the VPS:

```sh
cd /opt/nexus
git pull --ff-only
cd frontend
npm ci
npm run build
```

The static files are served directly from `dist`, so a successful build updates the files Nginx serves. Verify the page and assets at the staging URL after each deployment. Do not deploy unreviewed branches or secrets.

This staging deployment does not make backend, BTC data, signals, database, paper trading or live trading operational. It does not constitute PR approval, merge authorization, P11-13 acceptance or production deployment. See [the VPS staging deployment record](../docs/VPS_STAGING_DEPLOYMENT.md).
