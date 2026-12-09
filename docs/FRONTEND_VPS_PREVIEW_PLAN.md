> **Superseded on 2026-12-10:** The owner subsequently directed that the frontend be made available directly at `https://nexus.ubmpc.com`, rather than through a private SSH tunnel. The public frontend-only staging deployment has now been completed and verified. This document is retained as the historical plan that was replaced; do not follow its loopback-only/tunnel instructions as the current deployment procedure. See [VPS_STAGING_DEPLOYMENT.md](VPS_STAGING_DEPLOYMENT.md) for the actual configuration, verification and redeployment steps.

# Frontend-only VPS Preview Plan

**Status:** Prepared; not executed.  
**Owner direction:** Move quickly toward a visible Nexus Terminal preview on the Contabo VPS.  
**Scope:** Static frontend shell only. This is a private staging preview, not production.

## 1. Goal

Let the owner inspect the current Nexus Terminal interface in their normal desktop browser while keeping the unfinished application off the public internet.

The preview will:
- Serve the compiled React/Vite static files from the VPS.
- Bind the web server only to `127.0.0.1` on a dedicated high port (initial proposal: `127.0.0.1:8080`).
- Be viewed through an SSH local port-forward created in an SSH client such as Tabby.
- Require no public web listener, public DNS record, TLS certificate, backend or database.

The browser will use a local forwarded address such as `http://127.0.0.1:8080`. The exact forwarding setup will be confirmed during the live session.

## 2. Explicit exclusions

This preview does **not** include:
- Backend/API implementation or the separately gated P11-06 backend structure.
- Authentication, user accounts, database, live BTC feed, signals, news ingestion or trading.
- Live order execution, exchange/wallet connections or real financial data.
- Public exposure on ports 80/443, a public preview URL, DNS changes or production deployment.
- PR #6 merge, closure, final P11-13 acceptance or waiver of independent review/manual acceptance.

The interface must continue to identify itself as not deployed and must not fabricate operational data.

## 3. Safe execution sequence

### Stage A — Initial access and inspection
1. Owner opens Tabby and connects to the Contabo VPS using credentials stored locally. Passwords must never be pasted into ChatGPT or committed to GitHub.
2. Confirm host identity, Ubuntu release, disk/memory, existing users, listening ports, firewall state, SSH configuration and any existing workloads.
3. Do not assume the VPS is empty. Do not overwrite existing services, firewall rules or SSH settings before inspection.
4. Record a redacted baseline; never record passwords, private keys, tokens or sensitive host identifiers in the public repository.

### Stage B — Access hardening
1. Apply available Ubuntu security updates after checking package state and reboot requirements.
2. Create a dedicated non-root administrative account.
3. Configure SSH public-key authentication for that account and verify a second, independent login before changing the existing access path.
4. Confirm firewall policy and preserve the SSH management path before enabling or changing firewall rules. Do not lock out the owner.
5. Only after the new account/key login is verified, disable direct root SSH login and password SSH authentication where compatible with the provider's recovery path.
6. Keep inbound web ports closed. Re-check SSH access in a separate session before ending the initial session.

### Stage C — Build and serve the frontend privately
1. Confirm the exact PR #6 branch/head to preview; do not deploy an unreviewed or unexpected commit.
2. Build the frontend using the committed lockfile and reproducible install (`npm ci`, then `npm run build`).
3. Serve only the generated static `dist` files using a minimal static web server.
4. Bind the listener to loopback only (not `0.0.0.0` or the public interface).
5. Verify locally on the VPS that the page and static assets load and that no backend/API calls are represented as operational.
6. Use SSH local port forwarding from the owner's SSH client to open the page in the owner's browser.
7. Confirm externally that no public web port was opened and the preview is inaccessible without the SSH tunnel.

### Stage D — Owner visual review
1. Owner inspects the actual desktop interface and each of the nine sections plus Notifications.
2. Record defects and requested changes; fix them on the feature branch and rerun CI.
3. Complete the separate manual accessibility/device checklist and required independent review before P11-13 is considered complete.

## 4. Rollback

- Stop/disable the dedicated static preview service.
- Remove only the dedicated preview directory and its dedicated service configuration.
- Leave unrelated VPS services and data untouched.
- Keep SSH access and firewall configuration intact.
- Record the exact rollback and verification result.

## 5. Owner involvement and triggers

- **Now required:** Initial SSH connection is established in Tabby after independent ECDSA host-key verification through VNC. Owner keeps credentials locally. ChatGPT will guide each inspection/hardening step and will not ask for the password.
- **Not required for this private preview:** Creating `nexus.ubmpc.com` or changing DNS.
- **Later:** DNS becomes necessary only when a named HTTPS deployment is deliberately prepared. The owner must be told before that separate action.
- **Never bundle:** VPS access, DNS, public exposure and production deployment into one approval.

## 6. Current status

| Item | Status |
|---|---|
| Frontend source and automated checks | Latest PR #6 head passed Frontend CI #123 and Python CI #189 |
| SSH connection | Established and host key verified in Tabby |
| VPS baseline inspection | Initial read-only baseline captured: Ubuntu 24.04.5, 11 GiB RAM, 96 GiB root disk, Python/Git present, Docker absent; UFW inactive; SSH listens on IPv4/IPv6. Additional SSH/update/service checks pending |
| VPS hardening | Not started; must address inactive UFW and externally listening SSH after authentication/recovery checks |
| Static build/service | Not installed |
| SSH tunnel/browser preview | Not available yet |
| DNS / public HTTPS | Not needed for this private preview |
| Backend / database / live data | Not included |
| PR #6 merge / owner acceptance | Not authorized; outstanding review gates remain |

## 7. Security and governance notes

- The repository is intentionally public. Deploy no secrets or private configuration from it.
- Do not place VPS credentials, SSH private keys, tokens, database contents or monitoring URLs in repository files.
- Never disable the only working access path before verifying its replacement.
- Do not install unrelated services or expand the task into backend development.
- A successful private preview demonstrates that the frontend can be viewed on the VPS; it does not prove production readiness, accessibility acceptance or operational trading capability.
