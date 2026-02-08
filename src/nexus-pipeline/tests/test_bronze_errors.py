import unittest
from unittest.mock import MagicMock, patch
from layers.bronze import BronzeLayer
from minio.error import S3Error

class TestBronzeErrors(unittest.TestCase):

    @patch('layers.bronze.Minio') # Patch source client
    @patch('layers.bronze.MinioClient')
    def test_minio_connection_error(self, mock_minio_client, mock_minio_lib):
        # Simulate source client raising exception
        mock_source = mock_minio_lib.return_value
        mock_source.list_objects.side_effect = Exception("Connection Error")
        
        layer = BronzeLayer()
        metrics = layer.download_from_minio()
        # Should return error dict
        self.assertIn('error', metrics)

    @patch('layers.bronze.MinioClient')
    @patch('layers.bronze.convert_from_path')
    @patch('os.walk')
    @patch('os.remove')
    def test_pdf_corrupted(self, mock_remove, mock_walk, mock_convert, mock_minio):
        # Mock os.walk to return a file
        mock_walk.return_value = [
            ('temp_processing/01_pdfs/CCM', [], ['corrupt.pdf'])
        ]
        mock_convert.side_effect = Exception("Corrupted PDF")
        
        layer = BronzeLayer()
        metrics = layer.process_ocr()
        
        self.assertEqual(metrics['failed'], 1)
