# Nexus VPS staging deployment

**Status:** Automated frontend-only staging deployment succeeded on 2026-12-10 (GitHub Actions run #160); VPS SSH deployment account and GitHub credentials configured and verified.  
**URL:** [https://nexus.ubmpc.com](https://nexus.ubmpc.com)  
**Environment:** Contabo VPS, Ubuntu 24.04.5 LTS.  
**Scope:** Static React/Vite frontend only; not production.

## Owner direction

The owner wants the Nexus interface accessible directly at `nexus.ubmpc.com`, with frontend changes published to the same URL without repeatedly using Tabby. The private SSH-tunnel preview plan was superseded. The owner approved automatic deployment to this staging environment only, after frontend CI succeeds.

## Current deployment configuration

- DNS is managed through Spaceship. The `nexus` host A record points to the Contabo VPS.
- Nginx is installed, enabled and active.
- Nginx site configuration: `/etc/nginx/sites-available/nexus`, enabled at `/etc/nginx/sites-enabled/nexus`.
- Nginx serves the static Vite build from `/opt/nexus/frontend/dist` for `nexus.ubmpc.com`.
- Certbot installed a Let's Encrypt certificate and configured HTTPS with HTTP redirection.
- The owner confirmed that the dashboard renders at the public staging URL.
- Initial deployment verification: HTTPS homepage, JavaScript and CSS assets returned HTTP 200; `certbot renew --dry-run` succeeded; `systemctl is-active nginx` returned `active`.

## Automatic staging deployment

Workflow: [`.github/workflows/frontend.yml`](../.github/workflows/frontend.yml).

Once the one-time setup below is complete:

1. A push to either `feat/p11-13-frontend-shell` or `feat/btc-intelligence-core` that changes `frontend/**` or the frontend workflow starts frontend CI and, after all checks pass, may deploy the verified static frontend to staging. The workflow also declares `workflow_dispatch`; GitHub's UI may show **Run workflow** only when the workflow is available on the default branch. Until then, a workflow-file push on the feature branch can trigger the same CI/deployment path.
2. Locked dependency installation, seventeen UI tests, TypeScript/build, and Playwright/Chromium responsive and keyboard checks must all pass.
3. The build job uploads the verified static files as a short-lived artifact. A separate deployment job downloads only that artifact and deploys it to `/opt/nexus/frontend/dist` over SSH; the SSH key is never exposed to npm, tests or the browser-check job.
4. It verifies the deployed index file and checks the public HTTPS endpoint.
5. Pushes to pull requests do not deploy. Pushes to `main` do not deploy through this staging workflow. Documentation-only changes do not trigger a frontend deploy.
6. The deployment job is serialized. Before using the artifact, it checks the public branch head and skips a stale build; this prevents overlapping or out-of-order publication.

Deployment is gated by the repository variable `NEXUS_STAGING_DEPLOY_ENABLED`; it must be `true` for staging publication. The manual trigger and push trigger both use the same build checks, branch restriction, stale-build guard and deployment gate.

### One-time VPS setup (run in the Tabby VPS terminal)

This creates a dedicated unprivileged deployment account. It does not grant sudo access and does not use the root SSH account for GitHub Actions.

```sh
# Create a non-root deployment account if it does not already exist.
id nexus-deploy >/dev/null 2>&1 || sudo useradd --create-home --shell /bin/bash --user-group nexus-deploy
sudo passwd -l nexus-deploy

# Install a dedicated SSH public key for the account.
sudo install -d -m 700 -o nexus-deploy -g nexus-deploy /home/nexus-deploy/.ssh
sudo ssh-keygen -t ed25519 -a 64 -f /root/nexus-staging-deploy -N '' -C github-actions-nexus-staging
sudo install -m 600 -o nexus-deploy -g nexus-deploy /root/nexus-staging-deploy.pub /home/nexus-deploy/.ssh/authorized_keys
sudo chown -R nexus-deploy:nexus-deploy /home/nexus-deploy/.ssh

# Ensure the remote rsync receiver used by GitHub Actions is installed.
if ! command -v rsync >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y rsync
fi

# Give the deploy account write access to the static build, while Nginx (www-data) can read it.
sudo chown -R nexus-deploy:www-data /opt/nexus/frontend/dist
sudo find /opt/nexus/frontend/dist -type d -exec chmod 2775 {} +
sudo find /opt/nexus/frontend/dist -type f -exec chmod 664 {} +

# Show the VPS ECDSA host-key fingerprint for out-of-band verification.
sudo ssh-keygen -lf /etc/ssh/ssh_host_ecdsa_key.pub -E sha256

# Show the public host-key line to pin in GitHub after its fingerprint is verified.
ssh-keyscan -H -t ecdsa nexus.ubmpc.com 2>/dev/null

# Display the private deployment key locally so it can be copied directly into a GitHub secret.
# NEVER paste this private key into ChatGPT, a repository file, an issue or a pull request.
sudo cat /root/nexus-staging-deploy
```

Important:
- Compare the fingerprint from the VPS command with the fingerprint of the keyscan result (for example, save the keyscan line to a temporary file and run `ssh-keygen -lf <file> -E sha256`). The fingerprints must match before trusting the host-key line.
- Copy the private key directly from the Tabby terminal into the GitHub Actions secret described below. Do not send it in chat.
- After the GitHub secret is saved and the first deployment succeeds (confirmed by GitHub Actions run #160 on 2026-12-10), delete the VPS-side temporary private-key copy: `sudo rm -f /root/nexus-staging-deploy`. The public key remains in the deploy account's `authorized_keys`.

### One-time GitHub repository settings

In **UBMPC/nexus → Settings → Secrets and variables → Actions**, create:

Repository secret:
- `NEXUS_STAGING_SSH_PRIVATE_KEY`: the complete private key generated above, including BEGIN/END lines.

Repository variables:
- `NEXUS_STAGING_HOST`: `nexus.ubmpc.com`
- `NEXUS_STAGING_USER`: `nexus-deploy`
- `NEXUS_STAGING_KNOWN_HOSTS`: the exact `ssh-keyscan -H -t ecdsa nexus.ubmpc.com` output, only after its fingerprint has been verified against the VPS fingerprint.
- `NEXUS_STAGING_DEPLOY_ENABLED`: set to `true` only after all preceding setup and verification steps are complete. Until then, deployment remains disabled while CI can still run normally.

Do not create a GitHub secret for the host fingerprint or put any private key in the repository. The known-hosts line is public host-key material; it is stored as a repository variable to pin SSH host identity.

### Deployment permissions and limits

- The `nexus-deploy` account has no sudo privilege. Its SSH key is dedicated to staging publication; it is not a root/server-administration credential.
- The workflow uses strict SSH host-key checking; it does not trust an unverified `ssh-keyscan` result at runtime. The VPS must have `rsync` installed for the static-file transfer.
- The workflow has read-only GitHub repository permissions. The build/test job receives no deployment credentials. A separate gated deployment job receives the deploy key only on pushes to the two explicitly allowed frontend development branches, after the build job succeeds; it downloads the static artifact and does not check out or execute project scripts.
- The deployment target is only the existing static directory. The BTC branch can publish its frontend chart preview, but this does not deploy the backend, database, application secrets, production services or live trading components.
- Automatic deployment does not merge PR #6 or mark P11-13 accepted. It only publishes the current frontend branch to the already-approved public staging preview.

## Manual recovery deployment

If the GitHub deployment workflow is unavailable, use Tabby to deploy a specifically intended checkout after verifying its branch and commit:

```sh
cd /opt/nexus
git status --short --branch
git pull --ff-only
cd frontend
npm ci
npm run build
```

Then verify:

```sh
curl -sSI https://nexus.ubmpc.com
```

Do not pull an unreviewed branch or deploy a checkout that has not passed the required review/verification gates.

## Product and governance boundaries

This is a public staging preview of the frontend shell, not production.

Not connected or operational:
- Backend/API services.
- Live BTC market data or trading intelligence.
- Signals, news ingestion or analysis pipeline.
- Database or persistent application state.
- Paper trading or live order execution.
- Exchange or wallet integrations.

The staging deployment does not merge PR #6, approve P11-06/backend implementation, waive required three-AI review, complete manual accessibility/device acceptance, or constitute P11-13 owner acceptance.

## Historical plan

[`FRONTEND_VPS_PREVIEW_PLAN.md`](FRONTEND_VPS_PREVIEW_PLAN.md) records the earlier private loopback/SSH-tunnel proposal and is explicitly marked superseded. It is retained for history, not as the current operating procedure.


## Public BTC chart preview (2026-12-10)

The unauthenticated entry screen now offers **VIEW PUBLIC BTC CHART PREVIEW**. This opens a read-only Hyperliquid BTC perpetual candle chart without an access key. The authenticated Nexus workspace remains protected and still requires the backend auth service and a configured access key; neither is deployed/configured in this frontend-only staging environment. This preview exposes only public exchange market data and chart diagnostics, not private account data, signals, risk configuration or backend controls. The preview is for chart comparison only; OHLCV parity and timing against Hyperliquid's own UI still require manual owner verification.
