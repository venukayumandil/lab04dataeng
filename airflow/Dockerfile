FROM apache/airflow:3.1.8-python3.12
USER airflow
WORKDIR /opt/airflow
RUN python -m venv /opt/airflow/etl-venv && \
    /opt/airflow/etl-venv/bin/pip install --no-cache-dir \
        'psycopg[binary]==3.2.6' 'python-dotenv==1.0.1' && \
    python -m venv /opt/airflow/dbt-venv && \
    /opt/airflow/dbt-venv/bin/pip install --no-cache-dir \
        dbt-core==1.9.4 dbt-postgres==1.9.0
COPY --chown=airflow:root etl /opt/lab/etl
COPY --chown=airflow:root dbt /opt/lab/dbt
COPY --chown=airflow:root sql /opt/lab/sql
COPY --chown=airflow:root tests /opt/lab/tests
COPY --chown=airflow:root data/samples /opt/lab/data/samples
COPY --chown=airflow:root airflow/run_job.py /opt/lab/airflow/run_job.py
USER root
RUN mkdir -p /opt/lab/data/raw && touch /opt/lab/.env && \
    chown -R airflow:root /opt/lab
USER airflow
WORKDIR /opt/airflow
