from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime, timedelta
from layers.gold import (
    run_gold_init_schema,
    run_gold_dimensions,
    run_gold_fact_nfts,
    run_gold_fact_crf_fgts,
    run_gold_fact_cremesp,
    run_gold_fact_rental,
    run_gold_fact_cndt,
    run_gold_fact_cnd_rfb
)

default_args = {
    'owner': 'nexus',
    'depends_on_past': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'gold_layer',
    default_args=default_args,
    description='Gold Layer: Star Schema Loading',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['gold', 'clickhouse'],
) as dag:

    init_schema = PythonOperator(
        task_id='init_schema',
        python_callable=run_gold_init_schema,
    )

    build_dims = PythonOperator(
        task_id='build_dimensions',
        python_callable=run_gold_dimensions,
    )

    # Facts
    fact_nfts = PythonOperator(task_id='load_fact_nfts', python_callable=run_gold_fact_nfts)
    fact_fgts = PythonOperator(task_id='load_fact_crf_fgts', python_callable=run_gold_fact_crf_fgts)
    fact_cremesp = PythonOperator(task_id='load_fact_cremesp', python_callable=run_gold_fact_cremesp)
    fact_rental = PythonOperator(task_id='load_fact_rental', python_callable=run_gold_fact_rental)
    fact_cndt = PythonOperator(task_id='load_fact_cndt', python_callable=run_gold_fact_cndt)
    fact_rfb = PythonOperator(task_id='load_fact_cnd_rfb', python_callable=run_gold_fact_cnd_rfb)

    init_schema >> build_dims
    
    build_dims >> [fact_nfts, fact_fgts, fact_cremesp, fact_rental, fact_cndt, fact_rfb]
