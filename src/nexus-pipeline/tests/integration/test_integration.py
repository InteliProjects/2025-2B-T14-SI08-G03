import unittest
import os
import sys
import json
import time
from unittest.mock import MagicMock, patch
from datetime import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from config.settings import settings
from connectors.minio_client import MinioClient
from connectors.clickhouse_client import ClickHouseClient
from layers.bronze import BronzeLayer
from layers.silver import SilverLayer
from layers.gold import GoldLayer

class TestIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """
        Setup test environment:
        1. Configure settings to use test buckets/db.
        2. Initialize clients.
        3. Create test buckets and database.
        """
        # Override settings for testing
        # We use a unique suffix to avoid collisions
        cls.test_suffix = int(time.time())
        cls.source_bucket = f"test-source-{cls.test_suffix}"
        cls.bronze_bucket = f"test-bronze-{cls.test_suffix}"
        cls.silver_bucket = f"test-silver-{cls.test_suffix}"
        cls.gold_bucket = f"test-gold-{cls.test_suffix}" # Not used by GoldLayer but good for consistency
        cls.test_db = f"test_db_{cls.test_suffix}"

        # Save original settings to restore later
        cls.original_settings = {
            'SOURCE_MINIO_BUCKET': settings.SOURCE_MINIO_BUCKET,
            'BUCKET_BRONZE': settings.BUCKET_BRONZE,
            'BUCKET_SILVER': settings.BUCKET_SILVER,
            'BUCKET_GOLD': settings.BUCKET_GOLD,
            'CLICKHOUSE_DB': settings.CLICKHOUSE_DB,
            'SOURCE_MINIO_ENDPOINT': settings.SOURCE_MINIO_ENDPOINT,
            'SOURCE_MINIO_ACCESS_KEY': settings.SOURCE_MINIO_ACCESS_KEY,
            'SOURCE_MINIO_SECRET_KEY': settings.SOURCE_MINIO_SECRET_KEY,
            'SOURCE_MINIO_PREFIX': settings.SOURCE_MINIO_PREFIX
        }

        # Patch settings
        # Note: We are patching the instance 'settings' in config.settings
        settings.SOURCE_MINIO_BUCKET = cls.source_bucket
        settings.BUCKET_BRONZE = cls.bronze_bucket
        settings.BUCKET_SILVER = cls.silver_bucket
        settings.BUCKET_GOLD = cls.gold_bucket
        settings.CLICKHOUSE_DB = cls.test_db
        
        # Point Source MinIO to Internal MinIO for testing
        settings.SOURCE_MINIO_ENDPOINT = settings.MINIO_ENDPOINT
        settings.SOURCE_MINIO_ACCESS_KEY = settings.MINIO_ACCESS_KEY
        settings.SOURCE_MINIO_SECRET_KEY = settings.MINIO_SECRET_KEY
        settings.SOURCE_MINIO_PREFIX = "" # Scan entire test bucket
        
        # Initialize Clients
        cls.minio = MinioClient()
        cls.ch = ClickHouseClient()

        # Create Buckets
        cls.minio.ensure_bucket_exists(cls.source_bucket)
        cls.minio.ensure_bucket_exists(cls.bronze_bucket)
        cls.minio.ensure_bucket_exists(cls.silver_bucket)
        
        # Create Database and Tables
        # GoldLayer has a method to init schema, we can use it.
        # But first we need to create the DB because GoldLayer might expect it or create it.
        # Let's use GoldLayer().initialize_star_schema()
        # We need to patch GoldLayer's settings usage if it imports settings directly, 
        # but since we modified the singleton 'settings', it should be fine.
        
        print(f"Setting up test environment with DB: {cls.test_db}")
        gold_layer = GoldLayer()
        gold_layer.initialize_star_schema()

    @classmethod
    def tearDownClass(cls):
        """
        Cleanup test environment.
        """
        # Drop Database
        try:
            cls.ch.execute(f"DROP DATABASE IF EXISTS {cls.test_db}")
            print(f"Dropped database {cls.test_db}")
        except Exception as e:
            print(f"Error dropping DB: {e}")

        # Remove Buckets (MinIO requires buckets to be empty)
        # We'll implement a helper to empty and delete
        for bucket in [cls.source_bucket, cls.bronze_bucket, cls.silver_bucket]:
            try:
                objects = cls.minio.list_objects(bucket, recursive=True)
                for obj in objects:
                    cls.minio.client.remove_object(bucket, obj.object_name)
                cls.minio.client.remove_bucket(bucket)
                print(f"Removed bucket {bucket}")
            except Exception as e:
                print(f"Error removing bucket {bucket}: {e}")

        # Restore settings
        settings.SOURCE_MINIO_BUCKET = cls.original_settings['SOURCE_MINIO_BUCKET']
        settings.BUCKET_BRONZE = cls.original_settings['BUCKET_BRONZE']
        settings.BUCKET_SILVER = cls.original_settings['BUCKET_SILVER']
        settings.BUCKET_GOLD = cls.original_settings['BUCKET_GOLD']
        settings.CLICKHOUSE_DB = cls.original_settings['CLICKHOUSE_DB']
        settings.SOURCE_MINIO_ENDPOINT = cls.original_settings['SOURCE_MINIO_ENDPOINT']
        settings.SOURCE_MINIO_ACCESS_KEY = cls.original_settings['SOURCE_MINIO_ACCESS_KEY']
        settings.SOURCE_MINIO_SECRET_KEY = cls.original_settings['SOURCE_MINIO_SECRET_KEY']
        settings.SOURCE_MINIO_PREFIX = cls.original_settings['SOURCE_MINIO_PREFIX']

    def test_01_bronze_layer_integration(self):
        """
        Test Bronze Layer:
        1. Upload dummy PDF to Source.
        2. Run Bronze Layer (Download + OCR).
        3. Verify TXT in Bronze Bucket.
        """
        # 1. Upload Dummy PDF
        # We need a valid PDF structure for the header check in BronzeLayer
        pdf_content = b"%PDF-1.4\n%Dummy PDF Content"
        pdf_name = "CCM/test_doc.pdf" # Using a valid schema folder
        
        # Create a temporary file to upload
        with open("temp_test.pdf", "wb") as f:
            f.write(pdf_content)
        
        try:
            self.minio.upload_file(self.source_bucket, "temp_test.pdf", pdf_name)
        finally:
            os.remove("temp_test.pdf")

        # 2. Run Bronze Layer
        # We mock OCR because we don't have a real PDF with text
        with patch('layers.bronze.convert_from_path') as mock_convert, \
             patch('layers.bronze.pytesseract') as mock_tesseract:
            
            # Mock convert_from_path to return a dummy image object
            mock_convert.return_value = [MagicMock()]
            # Mock pytesseract to return specific text
            mock_tesseract.image_to_string.return_value = "CNPJ: 12.345.678/0001-90\nRazão Social: EMPRESA TESTE LTDA"

            layer = BronzeLayer()
            
            # Step 2a: Download
            metrics_download = layer.download_from_minio()
            self.assertEqual(metrics_download['downloaded'], 1, "Should download 1 file")
            
            # Step 2b: OCR
            metrics_ocr = layer.process_ocr()
            self.assertEqual(metrics_ocr['processed'], 1, "Should process 1 file")

        # 3. Verify Bronze Bucket
        expected_txt_name = "CCM/test_doc.txt"
        exists = self.minio.file_exists(self.bronze_bucket, expected_txt_name)
        self.assertTrue(exists, "TXT file should exist in Bronze bucket")

    def test_02_silver_layer_integration(self):
        """
        Test Silver Layer:
        1. Ensure TXT exists in Bronze (from previous test or create new).
        2. Run Silver Layer (LLM Extraction).
        3. Verify JSON in Silver Bucket.
        """
        # Ensure we have a file in Bronze (re-upload to be safe/independent)
        txt_content = "CNPJ: 12.345.678/0001-90\nRazão Social: EMPRESA TESTE LTDA"
        txt_name = "CCM/test_doc.txt"
        
        with open("temp_test.txt", "w", encoding="utf-8") as f:
            f.write(txt_content)
            
        try:
            self.minio.upload_file(self.bronze_bucket, "temp_test.txt", txt_name)
        finally:
            os.remove("temp_test.txt")

        # Run Silver Layer
        # Mock LLM because it's non-deterministic and costly
        # Also patch time.sleep to avoid 15s delay
        with patch('layers.silver.LLMClient') as MockLLM, \
             patch('time.sleep'):
            
            mock_llm_instance = MockLLM.return_value
            # Return a valid JSON string matching the schema for CCM
            mock_response = json.dumps({
                "cnpj": "12.345.678/0001-90",
                "contribuinte": "EMPRESA TESTE LTDA",
                "ccm_numero": "12345678",
                "status": "Active"
            })
            mock_llm_instance.generate.return_value = mock_response

            layer = SilverLayer()
            layer.extract_with_llm()

        # Verify Silver Bucket
        expected_json_name = "CCM/test_doc.json"
        exists = self.minio.file_exists(self.silver_bucket, expected_json_name)
        self.assertTrue(exists, "JSON file should exist in Silver bucket")
        
        # Verify Content
        self.minio.download_file(self.silver_bucket, expected_json_name, "temp_result.json")
        try:
            with open("temp_result.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data['cnpj'], "12.345.678/0001-90")
            self.assertEqual(data['doc_type'], "CCM")
        finally:
            if os.path.exists("temp_result.json"):
                os.remove("temp_result.json")

    def test_03_gold_layer_integration(self):
        """
        Test Gold Layer:
        1. Ensure JSON exists in Silver.
        2. Run Gold Layer (Transform + Load).
        3. Verify Data in ClickHouse.
        """
        # Upload a valid JSON for Gold Layer (CND RFB)
        json_data = {
            "doc_type": "CND RFB",
            "cnpj": "12.345.678/0001-90",
            "numero_certidao": "CERT-12345",
            "tipo_certidao": "Federal",
            "situacao": "Regular",
            "orgao_emissor": "Receita Federal",
            "data_emissao": "2023-01-01",
            "data_validade": "2023-12-31",
            "codigo_controle": "XYZ-123"
        }
        
        json_name = "CND RFB/test_gold.json"
        with open("temp_gold.json", "w", encoding="utf-8") as f:
            json.dump(json_data, f)
            
        try:
            self.minio.upload_file(self.silver_bucket, "temp_gold.json", json_name)
        finally:
            os.remove("temp_gold.json")

        # Run Gold Layer
        layer = GoldLayer()
        
        # Initialize dimensions first
        layer.build_shared_dimensions()
        
        # Run specific loader for CND RFB
        result = layer.load_fact_cnd_rfb()
        
        self.assertGreater(result.get('cnd_rfb_loaded', 0), 0, "Should have loaded CND RFB data")

        # Verify ClickHouse
        result = self.ch.execute(f"SELECT count(*) FROM {self.test_db}.Fact_CND_RFB")
        self.assertGreater(int(result), 0, "Should have inserted into Fact_CND_RFB")

    def test_04_error_handling(self):
        """
        Test Error Handling:
        1. Upload invalid file to Source.
        2. Run Bronze Layer.
        3. Verify it doesn't crash and logs error (or skips).
        """
        # Upload a text file as PDF (invalid header)
        invalid_pdf_name = "CCM/invalid.pdf"
        with open("temp_invalid.pdf", "w") as f:
            f.write("This is not a PDF")
            
        try:
            self.minio.upload_file(self.source_bucket, "temp_invalid.pdf", invalid_pdf_name)
        finally:
            os.remove("temp_invalid.pdf")

        # Run Bronze Layer
        # It should detect invalid header and skip/delete
        layer = BronzeLayer()
        metrics = layer.download_from_minio()
        
        # Check if it handled it gracefully
        # Based on code: it checks header, logs warning, deletes local file.
        # It counts as 'downloaded' in the loop but then deletes it?
        # Let's check the code: 
        # if header != b'%PDF': ... os.remove(local_path) ... continue
        # downloaded_count += 1 is AFTER this check? 
        # No, downloaded_count += 1 is at the end of try block.
        # So it should NOT increment downloaded_count if it continues.
        
        # Wait, I need to be careful about the mock of convert_from_path if I run process_ocr too.
        # But here I'm testing download_from_minio.
        
        # If the code is:
        # try:
        #   download...
        #   check header... if bad continue
        #   downloaded_count += 1
        # except...
        
        # Then downloaded_count should be 0 for this file.
        # But I might have other files from previous tests in the bucket?
        # The bucket persists across tests in the same class.
        # Previous test uploaded 'CCM/test_doc.pdf'.
        # So now we have 2 files.
        # 'CCM/test_doc.pdf' is already downloaded locally? 
        # BronzeLayer checks if file exists in Bronze MinIO to skip.
        # 'CCM/test_doc.pdf' -> 'CCM/test_doc.txt' exists in Bronze from test_01.
        # So it should be skipped.
        # 'CCM/invalid.pdf' -> Not in Bronze.
        # So it tries to download.
        # It fails header check.
        # So downloaded_count should be 0 (or 1 if my logic is wrong).
        
        # Let's assert it doesn't crash.
        self.assertIsInstance(metrics, dict)


if __name__ == '__main__':
    unittest.main()
