"""
Airflow DAG for Document Processing Pipeline
Runs every hour and processes PDFs through OCR, LLM extraction, and ClickHouse insertion
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.python import PythonSensor
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add your pipeline directory to Python path if needed
# sys.path.insert(0, '/path/to/your/pipeline/directory')

# Import your pipeline functions
# Assuming your pipeline code is in a module called 'document_pipeline'
try:
    from document_pipeline import (
        get_minio_client,
        ensure_bucket_exists,
        verify_clickhouse_connection,
        download_from_minio,
        run_ocr_pipeline,
        run_llm_extraction,
        load_existing_jsons,
        analyze_null_values,
        identify_fields_to_remove,
        process_null_recovery,
        print_final_null_report,
        save_processed_results,
        save_to_clickhouse,
        DATALAKE_BUCKET,
        DOWNLOAD_DIR
    )
except ImportError as e:
    print(f"Warning: Could not import pipeline functions: {e}")
    print("Make sure your pipeline code is accessible to Airflow")

# ========================================
# DAG DEFAULT ARGUMENTS
# ========================================

default_args = {
    'owner': 'data-engineering',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,  # One automatic retry
    'retry_delay': timedelta(minutes=5),
    'execution_timeout': timedelta(hours=2),  # Max 2 hours per task
}

# ========================================
# TASK FUNCTIONS
# ========================================

def check_for_new_files(**context):
    """
    Sensor function to check if there are new files in MinIO
    Returns True if new files exist, False otherwise
    """
    try:
        client = get_minio_client()
        
        # Check if bucket exists
        if not client.bucket_exists(DATALAKE_BUCKET):
            print(f"Bucket {DATALAKE_BUCKET} does not exist yet")
            return False
        
        # Get list of objects in MinIO
        objects = list(client.list_objects(DATALAKE_BUCKET, recursive=True))
        
        if not objects:
            print("No files found in MinIO")
            return False
        
        # Get list of already processed files locally
        local_pdfs = set(DOWNLOAD_DIR.rglob("*.pdf"))
        local_pdf_names = {pdf.name for pdf in local_pdfs}
        
        # Check for new files
        minio_pdf_names = {obj.object_name.split('/')[-1] for obj in objects if obj.object_name.endswith('.pdf')}
        
        new_files = minio_pdf_names - local_pdf_names
        
        if new_files:
            print(f"✅ Found {len(new_files)} new files to process")
            return True
        else:
            print("No new files to process")
            return False
            
    except Exception as e:
        print(f"❌ Error checking for new files: {e}")
        return False


def task_verify_connections(**context):
    """
    Task 1: Verify all connections (MinIO, ClickHouse)
    """
    print("\n" + "="*60)
    print("TASK 1: VERIFYING CONNECTIONS")
    print("="*60)
    
    # Verify ClickHouse
    if not verify_clickhouse_connection():
        raise Exception("❌ ClickHouse connection failed!")
    
    # Verify MinIO
    client = get_minio_client()
    if not ensure_bucket_exists(client, DATALAKE_BUCKET):
        raise Exception("❌ MinIO bucket creation/verification failed!")
    
    print("✅ All connections verified successfully")
    return True


def task_download_pdfs(**context):
    """
    Task 2: Download PDFs from MinIO
    """
    print("\n" + "="*60)
    print("TASK 2: DOWNLOADING PDFs FROM MINIO")
    print("="*60)
    
    downloaded_count = download_from_minio()
    
    if downloaded_count == 0:
        raise Exception("❌ No files downloaded. Check MinIO connection and data.")
    
    print(f"✅ Task completed: {downloaded_count} files available")
    
    # Push to XCom for next tasks
    context['ti'].xcom_push(key='pdf_count', value=downloaded_count)
    return downloaded_count


def task_run_ocr(**context):
    """
    Task 3: Run OCR on downloaded PDFs
    """
    print("\n" + "="*60)
    print("TASK 3: RUNNING OCR PROCESSING")
    print("="*60)
    
    ocr_count = run_ocr_pipeline()
    
    if ocr_count == 0:
        raise Exception("❌ No files processed by OCR")
    
    print(f"✅ Task completed: {ocr_count} files processed")
    
    context['ti'].xcom_push(key='ocr_count', value=ocr_count)
    return ocr_count


def task_llm_extraction(**context):
    """
    Task 4: Extract structured data using LLM (first pass)
    """
    print("\n" + "="*60)
    print("TASK 4: LLM EXTRACTION (FIRST PASS)")
    print("="*60)
    
    results = run_llm_extraction()
    
    if not results:
        print("⚠️ No new extractions, trying to load existing JSONs...")
        results = load_existing_jsons()
    
    if not results:
        raise Exception("❌ No data extracted and no existing JSONs found")
    
    total_records = sum(len(records) for records in results.values())
    print(f"✅ Task completed: {total_records} records extracted across {len(results)} document types")
    
    context['ti'].xcom_push(key='extraction_results', value=results)
    context['ti'].xcom_push(key='record_count', value=total_records)
    return results


def task_analyze_nulls(**context):
    """
    Task 5: Analyze null values in extracted data
    """
    print("\n" + "="*60)
    print("TASK 5: ANALYZING NULL VALUES")
    print("="*60)
    
    # Get results from previous task
    results = context['ti'].xcom_pull(task_ids='llm_extraction', key='extraction_results')
    
    if not results:
        raise Exception("❌ No extraction results available")
    
    null_statistics = analyze_null_values(results)
    
    context['ti'].xcom_push(key='null_statistics', value=null_statistics)
    return null_statistics


def task_identify_fields_to_remove(**context):
    """
    Task 6: Identify fields to remove based on null threshold
    """
    print("\n" + "="*60)
    print("TASK 6: IDENTIFYING FIELDS TO REMOVE")
    print("="*60)
    
    null_statistics = context['ti'].xcom_pull(task_ids='analyze_nulls', key='null_statistics')
    
    fields_to_remove = identify_fields_to_remove(null_statistics)
    
    context['ti'].xcom_push(key='fields_to_remove', value=fields_to_remove)
    return fields_to_remove


def task_recover_null_values(**context):
    """
    Task 7: Recover null values using LLM (second pass)
    """
    print("\n" + "="*60)
    print("TASK 7: RECOVERING NULL VALUES (SECOND PASS)")
    print("="*60)
    
    results = context['ti'].xcom_pull(task_ids='llm_extraction', key='extraction_results')
    null_statistics = context['ti'].xcom_pull(task_ids='analyze_nulls', key='null_statistics')
    fields_to_remove = context['ti'].xcom_pull(task_ids='identify_fields_to_remove', key='fields_to_remove')
    
    processed_results, recovery_stats = process_null_recovery(
        results, null_statistics, fields_to_remove
    )
    
    # Print final report
    print_final_null_report(null_statistics, recovery_stats)
    
    context['ti'].xcom_push(key='processed_results', value=processed_results)
    context['ti'].xcom_push(key='recovery_stats', value=recovery_stats)
    return processed_results


def task_save_to_datalake(**context):
    """
    Task 8: Save processed results to data lake
    """
    print("\n" + "="*60)
    print("TASK 8: SAVING TO DATA LAKE")
    print("="*60)
    
    processed_results = context['ti'].xcom_pull(task_ids='recover_null_values', key='processed_results')
    
    save_processed_results(processed_results)
    
    print("✅ Results saved to data lake")
    return True


def task_insert_clickhouse(**context):
    """
    Task 9: Insert data into ClickHouse
    """
    print("\n" + "="*60)
    print("TASK 9: INSERTING INTO CLICKHOUSE")
    print("="*60)
    
    processed_results = context['ti'].xcom_pull(task_ids='recover_null_values', key='processed_results')
    
    inserted_count = save_to_clickhouse(processed_results)
    
    if inserted_count == 0:
        raise Exception("❌ No records inserted into ClickHouse")
    
    print(f"✅ Task completed: {inserted_count} records inserted")
    
    context['ti'].xcom_push(key='inserted_count', value=inserted_count)
    return inserted_count


def task_final_report(**context):
    """
    Task 10: Generate final pipeline report
    """
    print("\n" + "="*60)
    print("✅ PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    # Gather all statistics
    pdf_count = context['ti'].xcom_pull(task_ids='download_pdfs', key='pdf_count')
    ocr_count = context['ti'].xcom_pull(task_ids='run_ocr', key='ocr_count')
    record_count = context['ti'].xcom_pull(task_ids='llm_extraction', key='record_count')
    recovery_stats = context['ti'].xcom_pull(task_ids='recover_null_values', key='recovery_stats')
    inserted_count = context['ti'].xcom_pull(task_ids='insert_clickhouse', key='inserted_count')
    
    # Calculate null recovery statistics
    if recovery_stats:
        total_nulls_before = sum(s['total_nulls_before'] for s in recovery_stats.values())
        total_nulls_recovered = sum(s['total_nulls_recovered'] for s in recovery_stats.values())
        total_fields_removed = sum(s['fields_removed'] for s in recovery_stats.values())
    else:
        total_nulls_before = total_nulls_recovered = total_fields_removed = 0
    
    print(f"\n📊 PIPELINE SUMMARY:")
    print(f"  📥 PDFs processed: {pdf_count}")
    print(f"  📄 TXTs generated: {ocr_count}")
    print(f"  📝 Records extracted: {record_count}")
    print(f"\n🔍 NULL VALUE TREATMENT:")
    print(f"  Initial null values: {total_nulls_before}")
    print(f"  Values recovered: {total_nulls_recovered}")
    print(f"  Fields removed: {total_fields_removed}")
    if total_nulls_before > 0:
        recovery_rate = (total_nulls_recovered / total_nulls_before * 100)
        print(f"  Recovery rate: {recovery_rate:.1f}%")
    print(f"\n💾 Records inserted into ClickHouse: {inserted_count}")
    print(f"\n⏱️  Execution time: {context['dag_run'].end_date - context['dag_run'].start_date}")
    
    return {
        'pdf_count': pdf_count,
        'ocr_count': ocr_count,
        'record_count': record_count,
        'inserted_count': inserted_count,
        'nulls_recovered': total_nulls_recovered
    }


# ========================================
# DAG DEFINITION
# ========================================

with DAG(
    dag_id='document_processing_pipeline',
    default_args=default_args,
    description='Process documents through OCR, LLM extraction, null recovery, and ClickHouse insertion',
    schedule_interval='@hourly',  # Run every hour
    start_date=datetime(2024, 1, 1),
    catchup=False,  # Don't run for past dates
    tags=['data-engineering', 'document-processing', 'llm', 'ocr'],
    max_active_runs=1,  # Only one run at a time
) as dag:
    
    # Task 0: Sensor to check for new files (optional - can be skipped)
    # This runs before the pipeline starts
    check_new_files = PythonSensor(
        task_id='check_new_files',
        python_callable=check_for_new_files,
        poke_interval=300,  # Check every 5 minutes
        timeout=600,  # Wait max 10 minutes
        mode='poke',
        soft_fail=True,  # Continue even if no new files
    )
    
    # Task 1: Verify connections
    verify_connections = PythonOperator(
        task_id='verify_connections',
        python_callable=task_verify_connections,
    )
    
    # Task 2: Download PDFs
    download_pdfs = PythonOperator(
        task_id='download_pdfs',
        python_callable=task_download_pdfs,
    )
    
    # Task 3: Run OCR
    run_ocr = PythonOperator(
        task_id='run_ocr',
        python_callable=task_run_ocr,
    )
    
    # Task 4: LLM Extraction (first pass)
    llm_extraction = PythonOperator(
        task_id='llm_extraction',
        python_callable=task_llm_extraction,
    )
    
    # Task 5: Analyze null values
    analyze_nulls = PythonOperator(
        task_id='analyze_nulls',
        python_callable=task_analyze_nulls,
    )
    
    # Task 6: Identify fields to remove
    identify_fields_to_remove_task = PythonOperator(
        task_id='identify_fields_to_remove',
        python_callable=task_identify_fields_to_remove,
    )
    
    # Task 7: Recover null values (second pass)
    recover_null_values = PythonOperator(
        task_id='recover_null_values',
        python_callable=task_recover_null_values,
    )
    
    # Task 8: Save to data lake
    save_to_datalake = PythonOperator(
        task_id='save_to_datalake',
        python_callable=task_save_to_datalake,
    )
    
    # Task 9: Insert into ClickHouse
    insert_clickhouse = PythonOperator(
        task_id='insert_clickhouse',
        python_callable=task_insert_clickhouse,
    )
    
    # Task 10: Final report
    final_report = PythonOperator(
        task_id='final_report',
        python_callable=task_final_report,
    )
    
    # ========================================
    # TASK DEPENDENCIES (LINEAR FLOW)
    # ========================================
    
    check_new_files >> verify_connections >> download_pdfs >> run_ocr >> llm_extraction
    llm_extraction >> analyze_nulls >> identify_fields_to_remove_task >> recover_null_values
    recover_null_values >> save_to_datalake >> insert_clickhouse >> final_report