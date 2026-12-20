"""Lab 04 complete DAG: orchestrate the existing pipeline."""

from datetime import datetime, timedelta, timezone
import subprocess

from airflow.sdk import dag, task


def run_job(name):
    subprocess.run(
        [
            "/opt/airflow/etl-venv/bin/python",
            "/opt/lab/airflow/run_job.py",
            name,
        ],
        check=True,
    )


@dag(
    dag_id="nyc_taxi_pipeline",
    schedule=timedelta(minutes=1),
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    max_active_runs=1,
    tags=["nibm", "lab04"],
)
def taxi_pipeline():
    @task
    def preflight():
        run_job("preflight")

    @task(retries=1, retry_delay=timedelta(seconds=15))
    def ingest():
        run_job("ingest")

    @task
    def build_models():
        run_job("build")

    @task
    def reconcile():
        run_job("verify")

    preflight() >> ingest() >> build_models() >> reconcile()


taxi_pipeline()