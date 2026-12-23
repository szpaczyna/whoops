#!/bin/sh
# Runs once, on the first start of an empty data volume.
set -eu

# \getenv reads the password inside psql, so it never appears in the process list.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv pw GRAFANA_DB_PASSWORD
CREATE ROLE grafana LOGIN PASSWORD :'pw';
GRANT CONNECT ON DATABASE whoop_data TO grafana;
GRANT USAGE ON SCHEMA public TO grafana;
-- Whoops grants SELECT on the data tables itself on startup, so this role
-- never receives access to whoop_token or whoop_schedule.
SQL
