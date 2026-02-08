# Nexus Pipeline - Final Documentation (Sprint 5)

# Table of Contents
[1. Introduction](#1-introduction)

[2. System Architecture](#2-system-architecture)

- [2.1. Data Flow](#21-data-flow)

[3.  Telemetry and Monitoring](#3-telemetry-and-monitoring)

- [3.1. Telemetry Dashboard](#31-telemetry-dashboard)

- [3.2. Key Features & Implementation](#32-key-features--implementation)

[4. Quality Assurance](#4-quality-assurance)

[5. Execution Instructions](#5-execution-instructions)

- [5.1. Running the Pipeline](#51-running-the-pipeline)

- [5.2. Accessing Telemetry](#52-accessing-telemetry)

- [5.3. Running Tests](#53-running-tests)

[6.  References](#6-references)




## 1. Introduction
**Nexus Pipeline** is a robust data engineering solution designed to process unstructured documents (PDFs), extract relevant information using Artificial Intelligence (LLMs), and make it available in an analytical format optimized for decision-making.

This documentation summarizes the final project architecture, focusing on the new implementations of **Telemetry** and **Automated Testing**.

## 2. System Architecture
The pipeline follows the **Medallion Architecture** (Bronze, Silver, Gold), orchestrated by **Apache Airflow**.

### 2.1. Data Flow
1.  **Bronze Layer (Ingestion & OCR)**:
    -   Collection of PDFs from S3 buckets (MinIO).
    -   Conversion of PDF to image and raw text extraction via OCR (Tesseract).
    -   Storage of raw texts (`.txt`).

2.  **Silver Layer (Structuring & Handling)**:
    -   Processing raw texts with LLM to extract structured fields (JSON).
    -   Schema validation and null data recovery.
    -   Storage of intermediate structured data.

3.  **Gold Layer (Analytical Modeling)**:
    -   Transformation of data into the **Star Schema** model (Facts and Dimensions).
    -   Loading into the **ClickHouse** Data Warehouse.
    -   Availability for BI tools and Dashboards.

## 3. Telemetry and Monitoring
To ensure real-time observability and pipeline health, a complete telemetry system was implemented. This system allows the operations team to monitor data flow, detect bottlenecks, and quickly diagnose errors.

### 3.1. Telemetry Dashboard
A visual interface developed in **Streamlit** provides centralized tracking of metrics.

-   **Location**: `src/nexus-pipeline/telemetry/dashboard.py`
-   **Access**: Available on the configured port (default 8501).

### 3.2. Key Features & Implementation
The telemetry module is composed of two main parts: a **Metrics API** (Flask) that collects data from the infrastructure, and a **Dashboard** (Streamlit) that visualizes it.

#### A. System Status Monitoring
Real-time health checks for critical components:
-   **Airflow**: Monitors the Webserver and Database connectivity.
-   **MinIO**: Checks bucket existence and accessibility.
-   **ClickHouse**: Verifies database connection and query execution.

#### B. Data Volume Metrics
Tracks the volume of data moving through the pipeline layers:
-   **File Counts**: Number of files in Bronze, Silver, and Gold buckets.
-   **Storage Usage**: Total size of buckets in bytes.
-   **Row Counts**: Number of records inserted into ClickHouse fact and dimension tables.
-   **Freshness**: Timestamp of the last modified object in each bucket to detect staleness.

#### C. Real-Time Logs
-   **Log Aggregation**: The dashboard reads directly from Airflow's log directory.
-   **Filtering**: Users can filter logs by severity (INFO, WARNING, ERROR) or search for specific keywords (e.g., specific filenames or error codes).

#### D. Prometheus Integration
-   The **Metrics API** (`src/nexus-pipeline/telemetry/metrics_api.py`) exposes all collected data in **Prometheus** format, allowing for easy integration with other monitoring tools like Grafana if needed in the future.

## 4. Quality Assurance
Quality assurance was ensured through a comprehensive automated testing strategy.

For a deep dive into the testing scenarios, coverage, and methodologies, please refer to the dedicated documentation:
👉 **[Unit and Integration Tests](Unit-and-Integration-Tests.md)**

### 4.1. Testing Strategy Overview
-   **Unit Tests**: Focus on isolating components using `unittest.mock`. We validate business logic, error handling, and "Happy Path" flows without relying on external services.
-   **Integration Tests**: Validate the end-to-end flow. These tests dynamically spin up test infrastructure (buckets with unique suffixes, temporary databases), run the full pipeline, and verify data persistence in MinIO and ClickHouse.

## 5. Execution Instructions

### 5.1. Running the Pipeline
1.  Configure environment variables in the `.env` file.
2.  Start the infrastructure:
    ```bash
    docker-compose up -d
    ```
3.  Access Airflow at `http://localhost:8080` and trigger the DAGs.

### 5.2. Accessing Telemetry
1.  Ensure telemetry containers are running.
2.  Access the Dashboard: `http://localhost:8501`.

### 5.3. Running Tests
To run the full test suite:
```bash
# Unit Tests
python -m unittest discover src/nexus-pipeline/tests

# Integration Tests
python -m unittest src/nexus-pipeline/tests/integration/test_integration.py
```

 # 6. References
Arquitetura & Data Engineering

Medallion Architecture
https://learn.microsoft.com/en-us/azure/databricks/lakehouse/medallion

Modern Data Pipelines
https://martinfowler.com/articles/data-monolith-to-mesh.html

🔗 Data Warehousing & OLAP

Star Schema explained
https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/

OLAP vs OLTP
https://aws.amazon.com/compare/the-difference-between-olap-and-oltp/

🔗 ClickHouse

ClickHouse for Analytics
https://clickhouse.com/docs/en/intro

🔗 Observability & Telemetry

Observability vs Monitoring
https://opentelemetry.io/docs/concepts/observability-primer/

Prometheus exposition format
https://prometheus.io/docs/instrumenting/exposition_formats/

🔗 Testing Data Pipelines

Testing data pipelines
https://www.databricks.com/blog/2021/06/02/testing-data-pipelines.html