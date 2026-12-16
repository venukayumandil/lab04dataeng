"""Lab 04 starter: implement the orchestration tasks and dependencies."""
from datetime import datetime, timedelta, timezone
import subprocess
from airflow.sdk import dag, task


def run_job(name):
    subprocess.run(
        ["/opt/airflow/etl-venv/bin/python",
         "/opt/lab/airflow/run_job.py", name],
        check=True,
    )


@dag(dag_id="nyc_taxi_pipeline", schedule=None,
     start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
     catchup=False, max_active_runs=1,
     tags=["nibm", "lab04"])
def taxi_pipeline():
    @task
    def preflight():
        run_job("preflight")

    # TODO: define ingestion, build_models, reconcile tasks.
    # TODO: configure ingestion retries and wire dependencies.
    preflight()


taxi_pipeline()
