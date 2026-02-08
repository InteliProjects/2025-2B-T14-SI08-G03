import os
import time
import random
import logging
import psycopg2
from flask import Flask, jsonify
from prometheus_client import Counter, Gauge, generate_latest
from minio import Minio
from clickhouse_driver import Client
import requests
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== Configuration ==========
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "your_access_key")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "your_secret_key")

CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "clickhouse")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_NATIVE_PORT", "9000"))

AIRFLOW_URL = os.getenv("AIRFLOW_URL", "http://airflow-webserver:8080")
AIRFLOW_DB_CONN = os.getenv("AIRFLOW_DB_CONN", "postgresql://airflow:airflow@postgres:5432/airflow")

# ========== Prometheus Metrics ==========
# System Status
system_status = Gauge("pipeline_system_status", "Status of pipeline components (1=Up, 0=Down)", ["component"])

# Data Volume Metrics
files_in_bucket = Gauge("pipeline_files_in_bucket", "Number of files in MinIO bucket", ["bucket"])
bucket_size_bytes = Gauge("pipeline_bucket_size_bytes", "Total size of MinIO bucket in bytes", ["bucket"])
bucket_last_modified = Gauge("pipeline_bucket_last_modified_timestamp", "Timestamp of last modified object in bucket", ["bucket"])

rows_in_table = Gauge("pipeline_rows_in_table", "Number of rows in ClickHouse table", ["table"])

# Pipeline Activity (Airflow)
dag_run_status = Gauge("airflow_dag_run_status", "Count of DAG runs by status", ["dag_id", "state"])
dag_last_run_duration = Gauge("airflow_dag_last_run_duration_seconds", "Duration of last DAG run in seconds", ["dag_id", "state"])

# ========== Helpers ==========
def check_minio():
    try:
        client = Minio(
            MINIO_ENDPOINT,
            access_key=MINIO_ACCESS_KEY,
            secret_key=MINIO_SECRET_KEY,
            secure=False
        )
        # Check buckets
        buckets = ["bronze", "silver", "gold"]
        
        for bucket in buckets:
            if client.bucket_exists(bucket):
                objects = list(client.list_objects(bucket, recursive=True))
                count = len(objects)
                total_size = sum(obj.size for obj in objects)
                
                last_mod = 0
                if objects:
                    # Get the most recent last_modified timestamp
                    last_mod = max(obj.last_modified.timestamp() for obj in objects)

                files_in_bucket.labels(bucket=bucket).set(count)
                bucket_size_bytes.labels(bucket=bucket).set(total_size)
                bucket_last_modified.labels(bucket=bucket).set(last_mod)
            else:
                files_in_bucket.labels(bucket=bucket).set(0)
                bucket_size_bytes.labels(bucket=bucket).set(0)
                bucket_last_modified.labels(bucket=bucket).set(0)
        
        system_status.labels(component="minio").set(1)
        return True
    except Exception as e:
        logger.error(f"MinIO check failed: {e}")
        system_status.labels(component="minio").set(0)
        return False

def check_clickhouse():
    try:
        client = Client(host=CLICKHOUSE_HOST, port=CLICKHOUSE_PORT)
        client.execute("SELECT 1")
        
        tables = client.execute("SHOW TABLES")
        for table in tables:
            table_name = table[0]
            count = client.execute(f"SELECT count() FROM {table_name}")[0][0]
            rows_in_table.labels(table=table_name).set(count)
            
        system_status.labels(component="clickhouse").set(1)
        return True
    except Exception as e:
        logger.error(f"ClickHouse check failed: {e}")
        system_status.labels(component="clickhouse").set(0)
        return False

def check_airflow_db():
    try:
        conn = psycopg2.connect(AIRFLOW_DB_CONN)
        cur = conn.cursor()
        
        # Query DAG run counts by status
        cur.execute("""
            SELECT dag_id, state, count(*) 
            FROM dag_run 
            GROUP BY dag_id, state
        """)
        rows = cur.fetchall()
        
        for row in rows:
            dag_id, state, count = row
            if state: # state can be None
                dag_run_status.labels(dag_id=dag_id, state=state).set(count)

        # Query last run duration
        cur.execute("""
            SELECT DISTINCT ON (dag_id) dag_id, state, start_date, end_date
            FROM dag_run
            WHERE end_date IS NOT NULL
            ORDER BY dag_id, end_date DESC
        """)
        rows = cur.fetchall()
        
        for row in rows:
            dag_id, state, start, end = row
            if start and end:
                duration = (end - start).total_seconds()
                dag_last_run_duration.labels(dag_id=dag_id, state=state).set(duration)

        cur.close()
        conn.close()
        system_status.labels(component="airflow_db").set(1)
        return True
    except Exception as e:
        logger.error(f"Airflow DB check failed: {e}")
        system_status.labels(component="airflow_db").set(0)
        return False

def check_airflow_api():
    try:
        response = requests.get(f"{AIRFLOW_URL}/health", timeout=5)
        if response.status_code == 200:
            system_status.labels(component="airflow_web").set(1)
            return True
        else:
            system_status.labels(component="airflow_web").set(0)
            return False
    except Exception as e:
        logger.error(f"Airflow API check failed: {e}")
        system_status.labels(component="airflow_web").set(0)
        return False

# ========== Routes ==========
@app.route("/metrics")
def metrics():
    # Update metrics on scrape
    check_minio()
    check_clickhouse()
    check_airflow_api()
    check_airflow_db()
    
    return generate_latest()

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
