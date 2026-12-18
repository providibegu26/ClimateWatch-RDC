"""DAG Airflow ClimateWatch RDC — ingestion NASA POWER puis transformation Gold.

Les retries Airflow complètent ceux du client HTTP. L'écriture bronze est idempotente
(clé city_id + obs_date) : une relance ne duplique pas les observations.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {
    "owner": "climatewatch",
    "retries": 3,
    "retry_delay": timedelta(minutes=2),
    "retry_exponential_backoff": True,
}


def _ingest():
    from ingestion.pipeline import run

    return run()


def _transform():
    from ingestion.transform import run

    return run()


with DAG(
    dag_id="climatewatch_ingest",
    description="Ingestion quotidienne NASA POWER et construction du star schema Gold",
    start_date=datetime(2026, 1, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["climatewatch", "rdc", "nasa-power"],
) as dag:
    ingest = PythonOperator(task_id="ingest_nasa_power", python_callable=_ingest)
    transform = PythonOperator(task_id="transform_gold", python_callable=_transform)
    ingest >> transform
