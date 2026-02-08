import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time
import os
import re
from datetime import datetime
from prometheus_client.parser import text_string_to_metric_families

st.set_page_config(page_title="Nexus Pipeline Telemetry", layout="wide", page_icon="🚀")

# Configuration
METRICS_URL = os.getenv("METRICS_URL", "http://telemetry-api:5000/metrics")
LOGS_DIR = os.getenv("LOGS_DIR", "/opt/airflow/logs")

st.title("🚀 Nexus Pipeline Telemetry & Observability")

def fetch_metrics():
    try:
        response = requests.get(METRICS_URL, timeout=2)
        metrics = {}
        for family in text_string_to_metric_families(response.text):
            for sample in family.samples:
                key = sample.name
                if sample.labels:
                    # Create a unique key based on labels
                    label_str = "_".join([f"{k}={v}" for k, v in sample.labels.items()])
                    key = f"{key}_{label_str}"
                metrics[key] = sample.value
        return metrics
    except Exception as e:
        st.error(f"Failed to fetch metrics from {METRICS_URL}: {e}")
        return None

def get_recent_logs(n_lines=100, search_term=None):
    log_data = []
    # Walk through the logs directory
    for root, dirs, files in os.walk(LOGS_DIR):
        for file in files:
            if file.endswith(".log"):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, "r") as f:
                        lines = f.readlines()
                        # Get last n lines
                        last_lines = lines[-n_lines:]
                        for line in last_lines:
                            if search_term and search_term.lower() not in line.lower():
                                continue
                                
                            log_entry = {
                                "file": file,
                                "path": filepath,
                                "content": line.strip(),
                                "level": "INFO"
                            }
                            
                            # Simple log level detection
                            if "ERROR" in line:
                                log_entry["level"] = "ERROR"
                            elif "WARNING" in line:
                                log_entry["level"] = "WARNING"
                            elif "CRITICAL" in line:
                                log_entry["level"] = "CRITICAL"
                                
                            log_data.append(log_entry)
                except Exception:
                    pass
    return log_data

# Main Layout
col1, col2 = st.columns([1, 3])

metrics = fetch_metrics()

with col1:
    st.subheader("System Status")
    
    if metrics:
        # Status Indicators
        airflow_web_status = metrics.get("pipeline_system_status_component=airflow_web", 0)
        airflow_db_status = metrics.get("pipeline_system_status_component=airflow_db", 0)
        minio_status = metrics.get("pipeline_system_status_component=minio", 0)
        clickhouse_status = metrics.get("pipeline_system_status_component=clickhouse", 0)
        
        st.metric("Airflow Web", "Online" if airflow_web_status == 1 else "Offline", delta_color="normal" if airflow_web_status == 1 else "inverse")
        st.metric("Airflow DB", "Online" if airflow_db_status == 1 else "Offline", delta_color="normal" if airflow_db_status == 1 else "inverse")
        st.metric("MinIO", "Online" if minio_status == 1 else "Offline", delta_color="normal" if minio_status == 1 else "inverse")
        st.metric("ClickHouse", "Online" if clickhouse_status == 1 else "Offline", delta_color="normal" if clickhouse_status == 1 else "inverse")
    else:
        st.warning("Could not connect to Telemetry API")

    st.divider()
    st.subheader("Data Freshness")
    if metrics:
        for key, value in metrics.items():
            if "pipeline_bucket_last_modified_timestamp" in key:
                bucket = key.split("bucket=")[1]
                if value > 0:
                    dt = datetime.fromtimestamp(value)
                    st.metric(f"{bucket.capitalize()} Last Modified", dt.strftime("%H:%M:%S"), delta=dt.strftime("%Y-%m-%d"))
                else:
                    st.metric(f"{bucket.capitalize()} Last Modified", "Never")

with col2:
    st.subheader("Pipeline Health & Activity")
    
    # Airflow DAG Runs
    if metrics:
        dag_data = []
        for key, value in metrics.items():
            if "airflow_dag_run_status" in key:
                # key format: airflow_dag_run_status_dag_id=example_dag_state=success
                parts = key.split("_")
                # This parsing is tricky with dynamic labels, let's use regex or simpler split if we know structure
                # Better approach: iterate keys and check prefix
                match = re.search(r"dag_id=(.*)_state=(.*)", key)
                if match:
                    dag_id = match.group(1)
                    state = match.group(2)
                    dag_data.append({"DAG": dag_id, "State": state, "Count": value})
        
        if dag_data:
            df_dags = pd.DataFrame(dag_data)
            fig_dags = px.bar(df_dags, x="DAG", y="Count", color="State", title="DAG Runs by Status", barmode="group",
                              color_discrete_map={"success": "green", "failed": "red", "running": "blue"})
            st.plotly_chart(fig_dags, use_container_width=True)
    
    # Storage Metrics
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Storage Usage")
        if metrics:
            bucket_size_data = []
            for key, value in metrics.items():
                if "pipeline_bucket_size_bytes" in key:
                    bucket = key.split("bucket=")[1]
                    size_mb = value / (1024 * 1024)
                    bucket_size_data.append({"Bucket": bucket, "Size (MB)": size_mb})
            
            if bucket_size_data:
                df_size = pd.DataFrame(bucket_size_data)
                fig_size = px.pie(df_size, values="Size (MB)", names="Bucket", title="Storage Distribution (MB)")
                st.plotly_chart(fig_size, use_container_width=True)

    with col_b:
        st.subheader("ClickHouse Rows")
        if metrics:
            table_data = []
            for key, value in metrics.items():
                if "pipeline_rows_in_table" in key:
                    table_name = key.split("table=")[1]
                    table_data.append({"Table": table_name, "Rows": value})
            
            if table_data:
                df_tables = pd.DataFrame(table_data)
                st.dataframe(df_tables, use_container_width=True, hide_index=True)

st.divider()

st.subheader("📝 Advanced Log Analysis")
search_term = st.text_input("Search Logs (Regex supported)", "")
log_level_filter = st.multiselect("Filter by Level", ["INFO", "WARNING", "ERROR", "CRITICAL"], default=["ERROR", "WARNING"])

if st.button("Refresh Logs"):
    logs = get_recent_logs(search_term=search_term)
    if logs:
        df_logs = pd.DataFrame(logs)
        
        # Filter by level
        if log_level_filter:
            df_logs = df_logs[df_logs["level"].isin(log_level_filter)]
            
        st.dataframe(
            df_logs, 
            use_container_width=True, 
            column_config={
                "content": st.column_config.TextColumn("Log Message", width="large"),
                "file": st.column_config.TextColumn("Source File", width="small"),
                "level": st.column_config.TextColumn("Level", width="small"),
            }
        )
        
        # Log Stats
        st.caption(f"Found {len(df_logs)} log entries matching criteria.")
        if not df_logs.empty:
            error_count = len(df_logs[df_logs["level"] == "ERROR"])
            st.metric("Error Count (in view)", error_count, delta_color="inverse")
            
    else:
        st.info("No logs found matching criteria.")

# Auto-refresh logic
if st.checkbox("Auto-refresh Metrics (10s)", value=True):
    time.sleep(10)
    st.rerun()
