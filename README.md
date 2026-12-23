[![Python](https://img.shields.io/badge/python-3.15-blue?style=flat-square)](https://www.python.org/downloads/release/python-3150/)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-shpaq-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/shpaq)
# Whoops

Whoops is a simple Flask application that imports your Whoop data into a PostgreSQL or MySQL database.  

**Features:**

- Manual and daily imports.
- Automatic API token refresh.
- A read-only REST API over the imported data.
- Two Grafana dashboards and a local Docker Compose stack that provisions them.

## Requirements

- Docker (or a Kubernetes cluster)
- A Whoop API **Client ID** and **Client Secret** from the [Whoop Developer Dashboard](https://developer-dashboard.whoop.com/)

> [!NOTE]
> The redirect URL configured for your Whoop app must match `REDIRECT_URI`, for example `http://localhost:5000/callback` for a single container or `http://localhost:5001/callback` for the local stack.

> [!NOTE]
> `SECRET_KEY` is required and must be provided via the environment. Generate one with:
> ```bash
> python -c 'import secrets; print(secrets.token_hex(32))'
> ```

# Getting Started

## Local stack

`docker-compose.yml` in the repository root runs Whoops, PostgreSQL and Grafana with both dashboards provisioned. Every port listens on `127.0.0.1` only.

1. Register `http://localhost:5001/callback` as a redirect URL of your Whoop app.
2. Copy `.env.example` to `.env` and fill in `CLIENT_ID`, `CLIENT_SECRET` and `SECRET_KEY`.
3. Start the stack:

   ```sh
   docker compose up -d
   ```

4. Open <http://localhost:5001/authorize>, then click **Import Now** on <http://localhost:5001>.
5. Open <http://localhost:3000> and log in as `admin` / `whoops`. The dashboards are in the **Whoop** folder.

The stack publishes Whoops on port 5001 because the macOS AirPlay Receiver holds port 5000. To use another port, set `WHOOPS_PORT` and register the matching redirect URL in the Whoop app.

To remove the stack together with its data:

```sh
docker compose down -v
```

### Settings

Set these in `.env` before the first start:

| Variable | Default | Used by |
|---|---|---|
| `POSTGRES_PASSWORD` | `whoops` | PostgreSQL user `whoops`, used by Whoops |
| `GRAFANA_DB_PASSWORD` | `grafana` | Read-only `grafana` database user for the datasource |
| `GRAFANA_DB_USER` | `grafana` | Role Whoops grants `SELECT` on the data tables on startup |
| `GRAFANA_ADMIN_PASSWORD` | `whoops` | Grafana `admin` login |
| `REDIRECT_URI` | `http://localhost:<WHOOPS_PORT>/callback` | OAuth redirect, must match the Whoop app |
| `WHOOPS_PORT` | `5001` | Whoops web UI and API |
| `POSTGRES_PORT` | `5432` | PostgreSQL, for your own SQL clients |
| `GRAFANA_PORT` | `3000` | Grafana |

PostgreSQL creates the `grafana` user on the first start of an empty volume. After you change `POSTGRES_PASSWORD` or `GRAFANA_DB_PASSWORD`, recreate the volume with `docker compose down -v`. `POSTGRES_PASSWORD` goes into the database URL, so use letters and digits only. Grafana expands `$NAME` in provisioning files, so `GRAFANA_DB_PASSWORD` must not contain `$`.

The `grafana` user can read only the four data tables (`whoop_cycle`, `whoop_recovery`, `whoop_sleep`, `whoop_workout`). Whoops grants that access on startup through `GRAFANA_DB_USER`; `whoop_token`, which holds the OAuth tokens, and `whoop_schedule` stay unreadable.

## With Docker

Using Docker compose, with an existing database:

```yaml
services:
  whoops:
    image: docker.io/szpaczyn/whoops:latest
    container_name: whoops
    ports:
      - "127.0.0.1:5000:5000"
    environment:
      CLIENT_ID: "<your-whoop-client-id-here>"
      CLIENT_SECRET: "<your-whoop-client-secret-here>"
      REDIRECT_URI: "http://localhost:5000/callback"
      SQLALCHEMY_DATABASE_URI: "postgresql+psycopg2://whoops:whoops@<db-host>:5432/whoop_data"
      SECRET_KEY: "<a-long-random-string>"
    restart: unless-stopped
```

or Docker run:

```bash
docker run -d \
  --name whoops \
  --network host \
  -e CLIENT_ID="<your-whoop-client-id>" \
  -e CLIENT_SECRET="<your-whoop-client-secret>" \
  -e REDIRECT_URI="http://localhost:5000/callback" \
  -e SQLALCHEMY_DATABASE_URI="postgresql+psycopg2://whoops:whoops@127.0.0.1:5432/whoop_data" \
  -e SECRET_KEY="<a-long-random-string>" \
  docker.io/szpaczyn/whoops:latest
```

`--network host` publishes port 5000 on every interface of the host. Block it with a firewall, or use the compose file above.

Update `SQLALCHEMY_DATABASE_URI` depending on your database:

- PostgreSQL: `postgresql+psycopg2://<user>:<password>@<host>:5432/whoop_data`
- MySQL: `mysql+pymysql://<user>:<password>@<host>:3306/whoop_data`

## Configuration

Whoops reads its settings from environment variables:

| Variable | Required | Description |
|---|---|---|
| `CLIENT_ID` | yes | Client ID of your Whoop app |
| `CLIENT_SECRET` | yes | Client secret of your Whoop app |
| `REDIRECT_URI` | yes | OAuth callback URL, ending in `/callback`; must match the Whoop app |
| `SQLALCHEMY_DATABASE_URI` | yes | Database URL, see above |
| `SECRET_KEY` | yes | Signs the session cookie that carries the OAuth state |
| `FLASK_INCREMENTAL_IMPORT_DAYS` | no | Days fetched by the scheduled daily import, default `7` |
| `GRAFANA_DB_USER` | no | PostgreSQL role that receives `SELECT` on the data tables on startup; unset skips the grant. Ignored on MySQL |

The container listens on port 5000 and runs as uid 10001. It writes nothing to disk, so a read-only root filesystem works.

## Upgrading

Whoops creates missing tables on startup but no longer alters existing ones. Installations older than 1.1.1 must upgrade to 1.3.8 first, start it once so it adds the newer columns, and then move to 1.4.0 or later.

Installations moving up from 1.5.1 must apply two changes by hand:

- Widen the workout user ID column, so user IDs above 2,147,483,647 import:
  `ALTER TABLE whoop_workout ALTER COLUMN user_id TYPE BIGINT;` (MySQL: `ALTER TABLE whoop_workout MODIFY user_id BIGINT;`).
- Volumes created before this change still give the `grafana` role `SELECT` on every table, including `whoop_token`. Revoke it:
  `REVOKE SELECT ON TABLE whoop_token, whoop_schedule FROM grafana;` followed by `ALTER DEFAULT PRIVILEGES FOR ROLE whoops IN SCHEMA public REVOKE SELECT ON TABLES FROM grafana;`, or recreate the volume with `docker compose down -v`.

# Kubernetes (Helm)

For Kubernetes deployments, use the Helm chart in the
[rpi-k3s](https://github.com/szpaczyna/rpi-k3s) repository:
`cluster/helm/whoops`. `templates/kubernetes.yaml` is a plain-manifest version
of the same chart: a `whoops-env` Secret, Service, Deployment, a `NetworkPolicy`
that admits only the gateway namespace, and a Gateway API `HTTPRoute`.

# Usage

> [!NOTE]
> OAuth tokens and the daily import time are persisted in the database, so
> restarting the application does not require re-authorization or
> rescheduling. Tokens are refreshed automatically before they expire.

> [!NOTE]
> Whoops has no login. Anyone who can reach its port can read your data and link the app to a different Whoop account. Keep it on localhost, or put it behind a reverse proxy or Ingress that requires authentication.

The examples use port 5000; the local stack uses 5001.

1. Navigate to [http://localhost:5000/authorize](http://localhost:5000/authorize) to authorize Whoops to access your Whoop data.
2. Navigate to [http://localhost:5000](http://localhost:5000) to set when the import job runs, disable it, or trigger a manual import.

> [!TIP]
> The scheduled daily import fetches the last `INCREMENTAL_IMPORT_DAYS` days
> (default 7, override with `FLASK_INCREMENTAL_IMPORT_DAYS`) and updates records
> that Whoop rescored. "Import Now" fetches the full history.

## REST API

All endpoints are `GET` and return JSON.

| Endpoint | Returns |
|---|---|
| `/api/v1/whoop/cycle` | Imported cycles |
| `/api/v1/whoop/recovery` | Imported recoveries |
| `/api/v1/whoop/activity/sleep` | Imported sleeps |
| `/api/v1/whoop/activity/workout` | Imported workouts |
| `/api/v1/whoop/user/profile` | Basic profile, fetched live from the Whoop API |
| `/api/v1/whoop/user/body` | Body measurements, fetched live from the Whoop API |

The four data endpoints return `{"records": [...]}`, newest first, in the Whoop API v2 record format. Add `range` to limit the records to a recent window: `7d`, `6m` (30 days per month) or `1y` (365 days), up to 3650 days. An invalid `range` returns `400` with `{"message": ...}`.

```sh
curl 'http://localhost:5000/api/v1/whoop/recovery?range=30d'
```

# Visualizing Your Data

## Whoops UI (Recommended for a Simple Setup)

For a lightweight, purpose-built UI to explore your Whoop metrics, you can use [whoops-ui](https://github.com/kryoseu/whoops-ui).

`whoops-ui` retrieves data directly from `whoops` or the Whoop API and provides a clean web interface for exploring and visualizing your data, including support for custom graphs and dashboards—without requiring Grafana.

## Grafana

`templates/` contains two dashboards for a PostgreSQL datasource: `whoop-recovery.json` (Recovery & Sleep Insights, also published on [grafana.com](https://grafana.com/grafana/dashboards/25022-whoops-recovery-sleep-insights/)) and `whoop-workout.json` (Workout Details). To use them in your own [Grafana](https://grafana.com/docs/grafana/latest/setup-grafana/installation/), import the JSON and pick your datasource. The [local stack](#local-stack) provisions both and opens Recovery & Sleep Insights as the home dashboard.

<img width="1249" height="1222" alt="260317_11h15m30s_screenshot" src="https://github.com/user-attachments/assets/b726578d-9b30-472b-a51f-249d2ddb84cc" />


Thank you for your support! 💛
