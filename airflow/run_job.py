"""Provided adapter: run the completed Lab 03 code without importing it into Airflow."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'etl'))
from common import MONTHS, CACHE, connect, fingerprint, path_for

ENV = ROOT / '.env'
ETL = Path('/opt/airflow/etl-venv/bin/python')
DBT = Path('/opt/airflow/dbt-venv/bin/dbt')
MARKER = ROOT / 'data/raw/fail_ingestion'
KEYS = ('DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD')


def execute(args, env=None):
    subprocess.run([str(arg) for arg in args], cwd=ROOT, env=env, check=True)


def dbt_environment():
    from dotenv import dotenv_values
    cfg = dotenv_values(ENV)
    if cfg.get('DB_NAME') != 'nyc_taxi_lab04' or cfg.get('DB_HOST') != 'warehouse':
        raise ValueError('Use the dedicated Lab 04 Compose warehouse')
    if not all(cfg.get(key) for key in KEYS):
        raise ValueError('Missing DB_* setting in .env')
    # Override any inherited DB_* values with the same config used by ETL.
    return {**os.environ, **{key: cfg[key] for key in KEYS}}


def run_dbt(command):
    execute([DBT, command, '--project-dir', ROOT / 'dbt',
             '--profiles-dir', ROOT / 'dbt'], env=dbt_environment())


def run_etl(*args):
    execute([ETL, ROOT / 'etl/cli.py', '--env-file', ENV, *args])


def preflight():
    for month in MONTHS:
        if not path_for(month).is_file():
            raise FileNotFoundError(f'Missing working fixture for {month}; run setup')
    run_dbt('debug')
    with connect(ENV) as conn, conn.cursor() as cur:
        cur.execute('SELECT current_database(), count(*) FROM raw.taxi_zones')
        database, zones = cur.fetchone()
        if database != 'nyc_taxi_lab04' or zones != 3:
            raise RuntimeError('Run setup against the dedicated sample database')


def ingest():
    # Deliberate failure persists until the marker is removed. No hidden reset.
    if MARKER.exists():
        run_etl('load', '--month', '2024-01', '--force', '--fail-after-delete')
        raise RuntimeError('Failure injection did not fail as expected')
    run_etl('backfill', '--start-month', '2024-01', '--end-month', '2024-03')


def verify():
    with connect(ENV) as conn, conn.cursor() as cur:
        cur.execute('SELECT source_month, checksum, loaded_rows FROM meta.loaded_files')
        ledger = {month: (checksum, count) for month, checksum, count in cur.fetchall()}
        cur.execute('SELECT source_month, count(*) FROM raw.yellow_taxi_trips GROUP BY 1')
        actual = dict(cur.fetchall())
        if set(ledger) != set(MONTHS) or set(actual) != set(MONTHS):
            raise RuntimeError('Expected exactly three source months')
        for month in MONTHS:
            if ledger[month] != (fingerprint(path_for(month)), actual[month]):
                raise RuntimeError(f'Ledger mismatch for {month}')
        cur.execute('SELECT count(*), coalesce(sum(fare_amount),0) FROM raw.yellow_taxi_trips')
        raw = cur.fetchone()
        cur.execute('SELECT count(*), coalesce(sum(fare_amount),0) FROM analytics_core.fct_trips')
        fact = cur.fetchone()
        cur.execute('SELECT coalesce(sum(trip_count),0), coalesce(sum(total_fare_amount),0) FROM analytics_marts.daily_taxi_report')
        report = cur.fetchone()
        if raw != fact or raw != report:
            raise RuntimeError(f'Reconciliation failed: {raw}, {fact}, {report}')
        print(f'RECONCILED: {raw[0]} trips / {raw[1]} total fare', flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('job', choices=['preflight', 'ingest', 'build', 'verify'])
    job = p.parse_args().job
    {'preflight': preflight, 'ingest': ingest,
     'build': lambda: run_dbt('build'), 'verify': verify}[job]()


if __name__ == '__main__':
    main()
