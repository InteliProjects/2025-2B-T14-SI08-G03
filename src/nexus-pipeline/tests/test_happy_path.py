import unittest
from unittest.mock import MagicMock, patch, mock_open
import os
from layers.bronze import BronzeLayer
from layers.silver import SilverLayer
from layers.gold import GoldLayer

class TestHappyPath(unittest.TestCase):

    @patch('layers.bronze.Minio') # Patch the Minio class used for source connection
    @patch('layers.bronze.MinioClient')
    @patch('layers.bronze.convert_from_path')
    @patch('layers.bronze.pytesseract')
    @patch('os.walk') # Use os.walk instead of os.listdir as per implementation
    @patch('os.remove')
    def test_bronze_full_flow(self, mock_remove, mock_walk, mock_tesseract, mock_convert, mock_minio_client, mock_minio_lib):
        # Setup mocks
        # Mock Internal Minio Client
        mock_minio_instance = mock_minio_client.return_value
        mock_minio_instance.file_exists.return_value = False
        
        # Mock Source Minio Client (from minio library)
        mock_source_client = mock_minio_lib.return_value
        # Mock list_objects to return a PDF in a valid schema folder
        mock_obj = MagicMock()
        mock_obj.object_name = 'CCM/test.pdf'
        mock_source_client.list_objects.return_value = [mock_obj]
        
        # Mock OCR
        mock_convert.return_value = ['image1']
        mock_tesseract.image_to_string.return_value = "Sample Text"
        
        # Mock os.walk for process_ocr
        # It yields (root, dirs, files)
        mock_walk.return_value = [
            ('temp_processing/01_pdfs/CCM', [], ['test.pdf'])
        ]
        
        # Run
        layer = BronzeLayer()
        
        # Mock open for PDF header check in download_from_minio
        with patch('builtins.open', mock_open(read_data=b'%PDF-1.4')):
            download_metrics = layer.download_from_minio()
            
        # Mock open for writing TXT in process_ocr
        with patch('builtins.open', mock_open()):
            ocr_metrics = layer.process_ocr()
        
        # Assert
        self.assertEqual(download_metrics['downloaded'], 1)
        self.assertEqual(ocr_metrics['processed'], 1)
        mock_minio_instance.upload_file.assert_called()

    @patch('layers.silver.MinioClient')
    @patch('layers.silver.LLMClient')
    @patch('builtins.open', new_callable=mock_open, read_data='Sample Text with FGTS')
    @patch('os.remove')
    def test_silver_full_flow(self, mock_remove, mock_file, mock_llm, mock_minio):
        # Setup mocks
        mock_minio_instance = mock_minio.return_value
        mock_minio_instance.list_objects.return_value = [MagicMock(object_name='test.txt')]
        mock_minio_instance.file_exists.return_value = False
        
        mock_llm_instance = mock_llm.return_value
        mock_llm_instance.generate.return_value = '{"field": "value"}'
        
        # Run
        layer = SilverLayer()
        metrics = layer.extract_with_llm()
        
        # Assert
        self.assertEqual(metrics['extracted'], 1)
        mock_minio_instance.upload_file.assert_called()

    @patch('layers.gold.MinioClient')
    @patch('layers.gold.ClickHouseClient')
    def test_gold_full_flow(self, mock_ch, mock_minio):
        # Setup mocks
        mock_minio_instance = mock_minio.return_value
        mock_minio_instance.list_objects.return_value = [MagicMock(object_name='test.json')]
        
        layer = GoldLayer()
        res = layer.initialize_star_schema()
        self.assertEqual(res['status'], 'schema_initialized')
