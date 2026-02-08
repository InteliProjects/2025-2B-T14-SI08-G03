from airflow import DAG
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime, timedelta

default_args = {
    'owner': 'nexus',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'full_pipeline',
    default_args=default_args,
    description='Orchestrate Full Pipeline',
    schedule_interval='@weekly',
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['orchestrator'],
) as dag:

    trigger_bronze = TriggerDagRunOperator(
        task_id='trigger_bronze',
        trigger_dag_id='bronze_layer',
        wait_for_completion=True
    )

    trigger_silver = TriggerDagRunOperator(
        task_id='trigger_silver',
        trigger_dag_id='silver_layer',
        wait_for_completion=True
    )

    trigger_gold = TriggerDagRunOperator(
        task_id='trigger_gold',
        trigger_dag_id='gold_layer',
        wait_for_completion=True
    )

    trigger_bronze >> trigger_silver >> trigger_gold
