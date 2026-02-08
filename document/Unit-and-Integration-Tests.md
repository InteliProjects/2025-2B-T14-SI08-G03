# Nexus Pipeline Test Suite (Sprint 5)

# Table of Contents
[1. Purpose and Structure](#1-purpose-and-structure)

- [1.1. Unit Tests (tests/)](#11-unit-tests-tests)

- [1.2. Integration Tests (tests/integration/)](#12-integration-tests-testsintegration)

[2. Code Coverage](#2-code-coverage)

[3. Maintenance and Best Practices](#3-maintenance-and-best-practices)

[4. References](#4-references)




This directory contains the automated test suite for the Nexus Pipeline project. The goal is to ensure the reliability, integrity, and robustness of the data pipeline, covering everything from utility functions to the complete data flow between Bronze, Silver, and Gold layers.

# 1. Purpose and Structure

The testing strategy is divided into two main categories:

## 1.1. Unit Tests (`tests/`)
Focus on testing isolated components, using *mocks* to simulate external dependencies (MinIO, ClickHouse, APIs). They ensure that business logic, error handling, and helper functions work as expected.

- **`test_happy_path.py`**: Verifies the ideal execution flow of the Bronze, Silver, and Gold layers.
- **`test_coverage_gap.py`**: Covers edge cases, utility functions (`utils/helpers.py`), and fallback behaviors.
- **`test_bronze_errors.py`**, **`test_silver_errors.py`**, **`test_gold_errors.py`**: Validate system resilience against failures (corrupted files, network drops, invalid data).
- **`test_dags.py`**: Ensures that Airflow DAGs are imported correctly and contain no syntax or definition errors.

## 1.2. Integration Tests (`tests/integration/`)
Validate the system's operation as a whole, interacting with real service instances in a controlled environment.

- **`test_integration.py`**: Executes an *End-to-End* (E2E) scenario:
    1.  File upload to MinIO (Source).
    2.  Bronze Processing (Download/OCR).
    3.  Silver Processing (LLM Extraction).
    4.  Gold Load (Transformation and Insertion into ClickHouse).
    5.  Verification of final data in the database.

---

# 2. Code Coverage

The suite is designed to achieve **>80% coverage**, encompassing:
- **Core Logic**: All data transformation and cleaning functions.
- **Data Flow**: Reading, processing, and writing in all layers.
- **Error Handling**: Recovery from network failures, invalid files, and API exceptions.
- **Infrastructure**: Real connectivity with MinIO and ClickHouse (in integration tests).
- **Orchestration**: Integrity of Airflow DAGs.

---

## How to Run Tests

Tests must be executed inside the `airflow-scheduler` container to ensure access to the correct dependencies and environment variables.

### Prerequisites
Ensure the Docker environment is running:
```bash
cd src/nexus-pipeline
docker-compose up -d
```

### 1. Run All Tests (Recommended)
To run the complete suite (Unit + Integration) with detailed output:
```bash
docker exec -t airflow-scheduler python -m unittest discover tests -v
```

### 2. Run Only Integration Tests
To validate only the communication between services:
```bash
docker exec -t airflow-scheduler python -m unittest tests/integration/test_integration.py -v
```

### 3. Run Only Unit Tests
To validate internal logic without depending on infrastructure:
```bash
docker exec -t airflow-scheduler python -m unittest tests/test_happy_path.py tests/test_coverage_gap.py -v
```

---

# 3. Maintenance and Best Practices

- **Isolation**: Integration tests create and destroy their own buckets and databases (`test_db_*`), ensuring they do not affect existing data.
- **Mocks**: Unit tests for expensive or non-deterministic components (like OCR and LLM) must always use mocks.
- **Cleanup**: The `tearDownClass` method in integration tests ensures no garbage (test buckets/tables) is left behind.

# 4. References
Python Testing (unittest + discovery)

Python unittest documentation (test cases, test suites, discovery):
https://docs.python.org/3/library/unittest.html
 
docs.python.org

unittest.mock documentation (mock objects, patching):
https://docs.python.org/3/library/unittest.mock.html
 
docs.python.org

unittest.mock examples (practical patch/mocking patterns):
https://docs.python.org/3/library/unittest.mock-examples.html
 
docs.python.org

Airflow DAG Testing & Best Practices

Apache Airflow Best Practices — includes guidance on testing DAGs:
https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
 
Apache Airflow

Astronomer guide: Testing Airflow DAGs (validation tests, unit tests, test approaches):
https://www.astronomer.io/docs/learn/testing-airflow
 
astronomer.io

Integration Testing with ClickHouse (useful for CI/E2E context)

ClickHouse docs: CI/CD idea — run ClickHouse in jobs and execute tests against it (via dbt integration docs, but the CI principle applies):
https://clickhouse.com/docs/integrations/dbt