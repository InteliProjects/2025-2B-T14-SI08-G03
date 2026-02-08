from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import random
import time

# 1. Define the default arguments for the DAG
default_args = {
    'owner': 'Group 3',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 2),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

# 2. Instantiate the DAG
dag = DAG(
    'simulated_etl_pipeline',
    default_args=default_args,
    description='A simple simulated ETL pipeline',
    schedule_interval=timedelta(days=1),
    catchup=False,
)

# 3. Define the Tasks (Python Functions)

def extract_data(**kwargs):
    """Simulates extracting data from a source."""
    print("Starting extraction...")
    time.sleep(2)  # Simulate network delay
    data_count = random.randint(100, 1000)
    print(f"Extracted {data_count} records.")
    # Push data to XCom (Airflow's mechanism to share data between tasks)
    kwargs['ti'].xcom_push(key='data_count', value=data_count)

def transform_data(**kwargs):
    """Simulates transforming the data."""
    # Pull data from the previous task
    ti = kwargs['ti']
    extracted_count = ti.xcom_pull(key='data_count', task_ids='extract_task')
    
    print(f"Transforming {extracted_count} records...")
    time.sleep(1)
    # Simulate filtering out some bad data
    clean_count = int(extracted_count * 0.9) 
    print(f"Transformation complete. {clean_count} clean records remaining.")
    ti.xcom_push(key='clean_count', value=clean_count)

def load_data(**kwargs):
    """Simulates loading data into a destination."""
    ti = kwargs['ti']
    clean_count = ti.xcom_pull(key='clean_count', task_ids='transform_task')
    
    print(f"Loading {clean_count} records into the data warehouse...")
    time.sleep(2)
    print("Data load complete successfully!")

# 4. Create Operators
with dag:
    extract_task = PythonOperator(
        task_id='extract_task',
        python_callable=extract_data,
    )

    transform_task = PythonOperator(
        task_id='transform_task',
        python_callable=transform_data,
    )

    load_task = PythonOperator(
        task_id='load_task',
        python_callable=load_data,
    )

    # 5. Set Dependencies
    # extract runs first, then transform, then load
    extract_task >> transform_task >> load_task