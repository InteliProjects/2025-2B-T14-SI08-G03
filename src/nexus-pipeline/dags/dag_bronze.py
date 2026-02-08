from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from layers.bronze import run_bronze_download, run_bronze_ocr

default_args = {
    'owner': 'nexus',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'bronze_layer',
    default_args=default_args,
    description='Bronze Layer: Download and OCR',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['bronze', 'ocr'],
) as dag:

    download_task = PythonOperator(
        task_id='download_pdfs',
        python_callable=run_bronze_download,
    )

    ocr_task = PythonOperator(
        task_id='process_ocr',
        python_callable=run_bronze_ocr,
    )

    download_task >> ocr_task
