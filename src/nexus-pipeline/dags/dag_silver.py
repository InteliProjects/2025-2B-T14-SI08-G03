from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime, timedelta
from layers.silver import run_silver_extraction, run_silver_null_recovery

default_args = {
    'owner': 'nexus',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'silver_layer',
    default_args=default_args,
    description='Silver Layer: LLM Extraction and Null Recovery',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['silver', 'llm'],
) as dag:

    extraction_task = PythonOperator(
        task_id='llm_extraction',
        python_callable=run_silver_extraction,
    )

    recovery_task = PythonOperator(
        task_id='null_recovery',
        python_callable=run_silver_null_recovery,
    )

    extraction_task >> recovery_task
