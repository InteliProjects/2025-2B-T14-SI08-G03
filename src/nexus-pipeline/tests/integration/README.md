# Integration Tests

These tests verify the full pipeline flow using real MinIO and ClickHouse instances.

## Prerequisites

1. **Docker Services**: Ensure MinIO and ClickHouse are running.
   ```bash
   cd src/nexus-pipeline
   docker-compose up -d
   ```

2. **Environment**:
   - Python 3.9+
   - Dependencies installed (`pip install -r requirements.txt`)
   - `poppler-utils` and `tesseract-ocr` installed (if running locally without Docker).

## Running Tests

Run the tests from the `src/nexus-pipeline` directory:

```bash
python -m unittest tests/integration/test_integration.py
```

## What is tested?

- **Bronze Layer**: Downloads PDF from Source MinIO, runs OCR (mocked), uploads TXT to Bronze MinIO.
- **Silver Layer**: Reads TXT from Bronze MinIO, extracts data via LLM (mocked), uploads JSON to Silver MinIO.
- **Gold Layer**: Reads JSON from Silver MinIO, transforms data, inserts into ClickHouse.

## Notes

- **Mocks**: 
  - `pytesseract` and `pdf2image` are mocked to avoid local binary dependencies and ensure stability.
  - `LLMClient` is mocked to avoid API costs and non-determinism.
- **Real Services**:
  - MinIO and ClickHouse are **NOT** mocked. The tests create temporary buckets and databases.
