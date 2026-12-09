# Nexus VPS staging deployment

**Status:** Public frontend-only staging deployed and verified on 2026-12-10.  
**URL:** [https://nexus.ubmpc.com](https://nexus.ubmpc.com)  
**Environment:** Contabo VPS, Ubuntu 24.04.5 LTS.  
**Scope:** Static React/Vite frontend only; not production.

## Owner direction

The owner requested that the Nexus interface be accessible directly at `nexus.ubmpc.com` and that frontend updates be visible at that same URL. The private SSH-tunnel preview plan was superseded. The owner does not want a local Mac preview or port-forward workflow.

## Deployment configuration

- DNS is managed through Spaceship. The `nexus` host A record points to the Contabo VPS; resolution was confirmed from the VPS.
- Nginx is installed, enabled and active.
- Nginx site configuration: `/etc/nginx/sites-available/nexus`, enabled at `/etc/nginx/sites-enabled/nexus`.
- Nginx serves the static Vite build from `/opt/nexus/frontend/dist` for server name `nexus.ubmpc.com`.
- The default Nginx site symlink was removed; the Nexus site is enabled.
- The frontend dependencies were installed with `npm ci`; `npm run build` completed successfully.
- Certbot installed a Let's Encrypt certificate and configured HTTPS with HTTP redirection.

## Verification evidence

The owner ran the following checks on 2026-12-10:

| Check | Result |
|---|---|
| `curl -sSI https://nexus.ubmpc.com` | HTTP 200 OK |
| JavaScript bundle URL | HTTP 200 OK |
| CSS bundle URL | HTTP 200 OK |
| `certbot renew --dry-run` | All simulated renewals succeeded |
| `systemctl is-active nginx` | `active` |

The served HTML contains the title `Nexus Terminal · UBMPC` and references the generated JavaScript and CSS bundles.

## Redeploying frontend changes

Only deploy the intended reviewed/approved checkout. On the VPS:

```sh
cd /opt/nexus
git status --short --branch
git pull --ff-only
cd frontend
npm ci
npm run build
```

Then verify the live page and assets:

```sh
curl -sSI https://nexus.ubmpc.com
```

The current Nginx document root points directly to the build output, so a successful Vite build replaces the static files served at the staging URL. Do not pull an unreviewed branch or commit. If the intended deployment ref changes, explicitly check it before pulling.

## Product and governance boundaries

This deployment is a public staging preview of the frontend shell. It does not mean the application is production-ready.

Not connected or operational:
- Backend/API services.
- Live BTC market data or trading intelligence.
- Signals, news ingestion or analysis pipeline.
- Database or persistent application state.
- Paper trading or live order execution.
- Exchange or wallet integrations.

The staging deployment does not merge PR #6, approve P11-06/backend implementation, waive required three-AI review, complete manual accessibility/device acceptance, or constitute P11-13 owner acceptance. Those gates remain separate.

## Historical plan

[FRONTEND_VPS_PREVIEW_PLAN.md](FRONTEND_VPS_PREVIEW_PLAN.md) records the earlier private loopback/SSH-tunnel proposal and is explicitly marked superseded. It is retained for history, not as the current operating procedure.


## Owner browser confirmation

On 2026-12-10, the owner opened `https://nexus.ubmpc.com` and confirmed that the Nexus dashboard is visible in the browser. This supplements the HTTP/asset/renewal checks above and confirms that the frontend shell renders at the public staging URL. It is not an acceptance of unfinished backend or trading functionality, nor formal phase acceptance.
