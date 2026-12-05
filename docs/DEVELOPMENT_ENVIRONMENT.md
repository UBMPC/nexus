# P11-02 — Cloud Python Development Environment

## Purpose and boundary
This environment provides reproducible cloud dependency resolution, builds and automated checks without requiring a Python runtime, package installation or test execution on the owner's Mac. GitHub-hosted standard Linux runners are ephemeral build/test workers; they are not the persistent Nexus runtime and do not replace later VPS/staging verification.

The repository is public. Standard GitHub-hosted runners are used without Codespaces, a VPS purchase, paid CI service or additional cloud provider.

## Runtime and dependency management
- Python minor line: 3.13.
- `.python-version`: `3.13`; CI installs the interpreter selected by this file.
- `pyproject.toml`: `requires-python = ">=3.13"`.
- `uv`: pinned to 0.13.9 in CI.
- `uv.lock`: committed exact dependency resolution with hashes; update it only through reviewed dependency changes.
- CI checks lock consistency with `uv lock --check` and installs with `uv sync --locked --all-groups --no-build`, so the hosted environment fails rather than compiling dependencies from source.
- Production install command: `uv sync --locked --no-dev --no-build`.

Core runtime dependencies in this foundation are FastAPI, Pydantic, NumPy, Pandas, SQLAlchemy, Alembic and Psycopg 3. Version ranges constrain major compatibility; the lockfile records the exact resolved versions. CI installation must use published wheels for the core compiled dependencies and fail rather than silently compiling them from source.

## CI security and reproducibility
- Runner image: `ubuntu-24.04`, not a moving `ubuntu-latest` label.
- Third-party GitHub Actions are pinned to full commit SHAs.
- Workflow default token permissions: `contents: read`.
- Test workflow uses `pull_request`, never `pull_request_target`; no repository secrets are needed or exposed.
- CI runs Ruff lint/format checks, strict mypy checks, pytest environment smoke tests and pip-audit. At this foundation stage, strict mypy covers `tests`; as application packages are introduced, they must be added to the strict type-check scope. The initial lockfile was generated on the hosted runner and committed through a one-time narrowly scoped write job. That bootstrap job is removed from the final workflow; ongoing validation uses only `contents: read`.
- `pip-audit` findings fail CI by default. Any accepted exception must be a named, narrowly scoped ignore with a documented rationale, owner, tracking reference and expiry/review date; never suppress findings ad hoc.
- Psycopg is currently installed with its `binary` extra for a self-contained wheel. This bundles libpq; security updates to that bundled library arrive through an updated Psycopg binary wheel and lockfile, not the VPS operating-system package manager. Reassess this choice during VPS build design.
- `.gitignore` excludes environment files, local database files, backups and private-key material.
- GitHub secret scanning and push protection are repository security settings. Their actual enabled state must be verified in GitHub settings; workflow files cannot prove that account-level setting.

## Known limitations
- Hosted runners are ephemeral; no state persists between jobs.
- They cannot validate private VPS access or production network paths.
- PostgreSQL service containers may support later integration tests, but they do not prove real WAL/PITR recovery.
- Chrony, systemd, firewall, disk, backup encryption/key recovery and live market-data network behavior remain later staging/VPS tasks.
- The owner's Mac may be used as a browser/editor/Git client only; no local Python runtime or test workflow is required.

## P11-02 evidence
Record the PR, commit SHA, GitHub Actions run, lockfile, dependency-audit result, runner image, Python version and tool version. P11-02 is not complete until the committed-lock CI run passes and the evidence is reviewed.
