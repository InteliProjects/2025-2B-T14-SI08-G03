import unittest
from unittest.mock import MagicMock, patch, mock_open
import os
import json
from datetime import datetime
from utils.helpers import (
    clean_cnpj, generate_hash_id, parse_date, safe_decimal, 
    get_region, clean_llm_json, validate_extracted_data
)
from layers.bronze import BronzeLayer
from layers.silver import SilverLayer
from layers.gold import GoldLayer
from connectors.clickhouse_client import ClickHouseClient

class TestUtilsHelpers(unittest.TestCase):
    def test_clean_cnpj(self):
        self.assertEqual(clean_cnpj("12.345.678/0001-90"), "12345678000190")
        self.assertEqual(clean_cnpj("12345678000190"), "12345678000190")
        self.assertEqual(clean_cnpj(""), "")
        self.assertEqual(clean_cnpj(None), "")

    def test_generate_hash_id(self):
        self.assertIsInstance(generate_hash_id("test"), int)
        self.assertEqual(generate_hash_id("test"), generate_hash_id("test"))
        self.assertNotEqual(generate_hash_id("test"), generate_hash_id("test2"))
        self.assertEqual(generate_hash_id(None), 0)

    def test_parse_date(self):
        self.assertEqual(parse_date("2023-01-01"), datetime(2023, 1, 1))
        self.assertEqual(parse_date("01/01/2023"), datetime(2023, 1, 1))
        self.assertEqual(parse_date("2023-01-01T12:00:00"), datetime(2023, 1, 1, 12, 0))
        self.assertIsNone(parse_date("invalid"))
        self.assertIsNone(parse_date(None))

    def test_safe_decimal(self):
        self.assertEqual(safe_decimal("R$ 1.234,56"), 1234.56)
        self.assertEqual(safe_decimal("1234,56"), 1234.56)
        self.assertEqual(safe_decimal(100), 100.0)
        self.assertEqual(safe_decimal("invalid"), 0.0)
        self.assertEqual(safe_decimal(None), 0.0)

    def test_get_region(self):
        self.assertEqual(get_region("SP"), "Sudeste")
        self.assertEqual(get_region("sp"), "Sudeste")
        self.assertEqual(get_region("XX"), "Desconhecida")

    def test_clean_llm_json(self):
        self.assertEqual(clean_llm_json('{"key": "value"}'), {"key": "value"})
        self.assertEqual(clean_llm_json('```json\n{"key": "value"}\n```'), {"key": "value"})
        self.assertEqual(clean_llm_json('invalid'), {})

    def test_validate_extracted_data(self):
        self.assertTrue(validate_extracted_data({"a": 1, "b": 2, "c": 3}, min_fields=3))
        self.assertFalse(validate_extracted_data({"a": 1, "b": 2}, min_fields=3))
        self.assertFalse(validate_extracted_data({}, min_fields=3))

class TestBronzeLayerEdgeCases(unittest.TestCase):
    @patch('layers.bronze.MinioClient')
    @patch('layers.bronze.convert_from_path')
    @patch('layers.bronze.pytesseract')
    @patch('os.walk')
    @patch('os.remove')
    @patch('builtins.open', new_callable=mock_open)
    def test_process_ocr_partial_failure(self, mock_file, mock_remove, mock_walk, mock_tesseract, mock_convert, mock_minio):
        # Setup: 2 files, one fails OCR
        mock_walk.return_value = [
            ('temp_processing/01_pdfs/CNPJ', [], ['good.pdf', 'bad.pdf'])
        ]
        
        # Mock convert_from_path to succeed for both (returns list of images)
        mock_convert.return_value = [MagicMock()]
        
        # Mock pytesseract to fail for the second file
        mock_tesseract.image_to_string.side_effect = ["Good Text", Exception("OCR Error")]
        
        layer = BronzeLayer()
        metrics = layer.process_ocr()
        
        self.assertEqual(metrics['processed'], 1)
        self.assertEqual(metrics['failed'], 1)

class TestSilverLayerEdgeCases(unittest.TestCase):
    @patch('layers.silver.MinioClient')
    @patch('layers.silver.LLMClient')
    @patch('time.sleep') # Skip sleep
    def test_extract_with_llm_missing_schema(self, mock_sleep, mock_llm, mock_minio):
        mock_minio_instance = mock_minio.return_value
        # File with unknown category
        mock_minio_instance.list_objects.return_value = [MagicMock(object_name='UNKNOWN/file.txt')]
        mock_minio_instance.file_exists.return_value = False
        
        layer = SilverLayer()
        
        # Should skip without error
        with patch('builtins.open', mock_open(read_data="text")):
            layer.extract_with_llm()
            
        # Verify generate was NOT called
        mock_llm.return_value.generate.assert_not_called()

class TestGoldLayerEdgeCases(unittest.TestCase):
    @patch('layers.gold.ClickHouseClient')
    @patch('layers.gold.MinioClient')
    def test_safe_batch_insert_fallback(self, mock_minio, mock_ch):
        mock_ch_instance = mock_ch.return_value
        
        # First batch_insert fails, then individual inserts succeed
        mock_ch_instance.batch_insert.side_effect = [Exception("Batch Fail"), None, None]
        
        layer = GoldLayer()
        data = [{"id": 1}, {"id": 2}]
        
        # We need to access the private method or trigger it via a public one.
        # Since it's python, we can call private method for testing purposes.
        layer._safe_batch_insert("table", data, "TestTable")
        
        # Should have called batch_insert 3 times (1 batch + 2 individuals)
        self.assertEqual(mock_ch_instance.batch_insert.call_count, 3)

    @patch('layers.gold.ClickHouseClient')
    @patch('layers.gold.MinioClient')
    def test_ensure_geography_cache(self, mock_minio, mock_ch):
        mock_ch_instance = mock_ch.return_value
        mock_ch_instance.execute.return_value = [] # No existing geo
        
        layer = GoldLayer()
        
        # First call: inserts and caches
        pk1 = layer._ensure_geography("Sao Paulo", "SP")
        
        # Second call: returns from cache (no DB call)
        mock_ch_instance.execute.reset_mock()
        mock_ch_instance.batch_insert.reset_mock()
        
        pk2 = layer._ensure_geography("Sao Paulo", "SP")
        
        self.assertEqual(pk1, pk2)
        mock_ch_instance.execute.assert_not_called()
        mock_ch_instance.batch_insert.assert_not_called()

class TestClickHouseClient(unittest.TestCase):
    @patch('requests.post')
    def test_execute_success(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "result"
        mock_post.return_value = mock_response
        
        client = ClickHouseClient()
        result = client.execute("SELECT 1")
        self.assertEqual(result, "result")

    @patch('requests.post')
    def test_execute_failure(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = Exception("HTTP Error")
        mock_post.return_value = mock_response
        
        client = ClickHouseClient()
        with self.assertRaises(Exception):
            client.execute("SELECT 1")

if __name__ == '__main__':
    unittest.main()
