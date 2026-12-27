
#!/bin/bash

set -e

psql \
    -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=airflow_db="$AIRFLOW_DB" \
    --set=airflow_user="$AIRFLOW_DB_USER" \
    --set=airflow_password="$AIRFLOW_DB_PASSWORD" \
    <<'EOSQL'

-- Create the Airflow role if it does not exist
SELECT format(
    'CREATE ROLE %I LOGIN PASSWORD %L',
    :'airflow_user',
    :'airflow_password'
)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_roles
    WHERE rolname = :'airflow_user'
) \gexec

-- Create the Airflow database if it does not exist
SELECT format(
    'CREATE DATABASE %I OWNER %I',
    :'airflow_db',
    :'airflow_user'
)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_database
    WHERE datname = :'airflow_db'
) \gexec

EOSQL
