#!/bin/sh
# Runs once, on the first start of an empty data volume.
set -eu

# \getenv reads the password inside psql, so it never appears in the process list.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv pw GRAFANA_DB_PASSWORD
CREATE ROLE grafana LOGIN PASSWORD :'pw';
GRANT CONNECT ON DATABASE whoop_data TO grafana;
GRANT USAGE ON SCHEMA public TO grafana;
-- Whoops creates the tables later, on its first start.
ALTER DEFAULT PRIVILEGES FOR ROLE whoops IN SCHEMA public GRANT SELECT ON TABLES TO grafana;
SQL
