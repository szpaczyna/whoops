Flask app that imports Whoop data (cycles, sleep, recovery, workouts) into PostgreSQL or MySQL, with a web UI, a REST API, and APScheduler import jobs.

## Repository layout

- `src`: the app, started with `python -m src.main`. `src/ext` holds `database.py`, `jobs.py`, `restapi/`, and `webui/`. `src/models` holds the table models. `src/whoop.py` is the Whoop API client.
- `tests`: pytest suite. `pyproject.toml` sets `testpaths`.
- `templates`: Grafana dashboards (`whoop-*.json`) and `kubernetes.yaml`, a plain-manifest version of the Helm chart.
- `grafana/provisioning` and `postgres/init-grafana-user.sh`: Grafana provisioning and the read-only database user for the local stack.
- `docker-compose.yml`, `Dockerfile`: local stack and image. `.env.example` lists the stack settings.
- `README.md` documents user-facing behavior. `DOCKERHUB.md` is the Docker Hub overview text.
- The Helm chart lives in the `szpaczyna/rpi-k3s` repository under `cluster/helm/whoops`, not here.

## Commands to prefer

- Run commands inside a virtualenv. `pip install -r requirements.txt -r requirements-dev.txt` installs the dependencies.
- `python -m pytest -q` runs the tests, as CI does.
- `docker compose up -d` starts the local stack. Ask before `docker compose down -v`: it deletes the stack's data volumes.

## CI and validation rules

- `.github/workflows/continuous-integration.yml` is the source of truth. It runs on pull requests and manual dispatch: hadolint on `Dockerfile`, yamllint on `.github/workflows`, and pytest.
- `.github/workflows/docker-build.yml` builds the image on pull requests without pushing.
- Keep new workflow YAML clean under the yamllint config in `continuous-integration.yml`.

## Release and commits

- Release Please (`.github/workflows/release.yml`, on push to `main`) reads Conventional Commits. `feat:` raises the minor version and `fix:` the patch version.
- `release.yml` calls `continuous-integration.yml` through `workflow_call` and publishes the image only when that run passes.
- Renovate titles dependency updates `fix(deps): ...` and labels them `dependencies` and `patch`, so they release as patch versions.
- Do not edit `CHANGELOG.md` or `.release-please-manifest.json`. The `version` in `pyproject.toml` is not the release version, so leave it alone.
- Ask before committing, and show the commit message first. Do not add AI attribution (for example `Co-Authored-By`) to commits, PRs, or messages.

## Python and dashboard rules

- Update `DOCKERHUB.md` by hand when a change alters the features or settings it describes. No workflow syncs it.
- Whoops creates missing tables on startup but does not alter existing ones. Add an upgrade note to the "Upgrading" section of `README.md` when a change alters the schema.
- A dashboard in `templates` that uses `${DS_POSTGRES}` must define a `DS_POSTGRES` datasource variable, because file provisioning ignores `__inputs`. `tests/test_dashboards.py` enforces this.

## Privacy and secrets rules

- Whoop data is personal health data. Tests use synthetic data. Do not commit exports, database dumps, or real API responses.
- `.env.example` names `CLIENT_ID`, `CLIENT_SECRET`, `SECRET_KEY`, `POSTGRES_PASSWORD`, `GRAFANA_DB_PASSWORD`, and `GRAFANA_ADMIN_PASSWORD`. Keep real values out of the repository, logs, and examples.
- Do not log OAuth tokens or `CLIENT_SECRET`.

## What to avoid

- Do not add dependencies, frameworks, or modules for a localized change.
- Do not change the database URL format or the default ports without updating `README.md` and `DOCKERHUB.md`.
