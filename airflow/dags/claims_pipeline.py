"""
Nightly claims analytics pipeline.

Ingest → dbt run → dbt test → anomaly detection → dashboard refresh.
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator


default_args = {
    "owner": "data-analytics",
    "depends_on_past": False,
    "email_on_failure": True,
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
}


with DAG(
    dag_id="healthcare_claims_pipeline",
    default_args=default_args,
    description="Nightly claims ETL + dbt + fraud detection",
    start_date=datetime(2026, 1, 1),
    schedule_interval="0 3 * * *",
    catchup=False,
    tags=["healthcare", "analytics"],
) as dag:

    ingest_claims = BashOperator(
        task_id="ingest_claims_bronze",
        bash_command="python /opt/scripts/ingest_claims.py",
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command="cd /opt/dbt && dbt run --profiles-dir . --target prod",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="cd /opt/dbt && dbt test --profiles-dir . --target prod",
    )

    anomaly_detection = BashOperator(
        task_id="fraud_anomaly_detection",
        bash_command="python /opt/scripts/anomaly_detection.py --contamination 0.02",
    )

    refresh_powerbi = BashOperator(
        task_id="refresh_powerbi_datasets",
        bash_command="python /opt/scripts/refresh_powerbi.py",
    )

    ingest_claims >> dbt_run >> dbt_test >> anomaly_detection >> refresh_powerbi
