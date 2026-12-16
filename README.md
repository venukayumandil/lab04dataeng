# NIBM Lab 04 — Workflow orchestration

Continue Lab 03 using Apache Airflow 3.1.8 and the three bundled synthetic TLC-style CSVs.
The previous ETL and dbt code is complete; implement the four-task DAG in `airflow/dags/taxi_pipeline.py`.
Use the separate LMS instructions. No TLC downloads, external object storage or full backfill.

Requirements: Git, Docker Engine/Desktop and Compose v2, network for first image build only.
The disposable warehouse and Airflow metadata use separate databases in the Compose PostgreSQL instance.
The web UI is bound to localhost:8085; no PostgreSQL host port is published.
Copy `.env.example` to `.env` before starting; these are local classroom credentials only.

```bash
docker compose up -d --build
docker compose exec airflow /opt/airflow/etl-venv/bin/python /opt/lab/etl/cli.py setup
```

Do not trigger the starter DAG until all tasks and dependencies are implemented.
Only edit the DAG for the core lab. After any edits to the baked adapter/ETL/dbt code, rebuild the image.
Never run `docker compose down -v` unless explicitly resetting this disposable lab stack.
Do not commit credentials, raw working files, PDFs or LMS submission documents.
