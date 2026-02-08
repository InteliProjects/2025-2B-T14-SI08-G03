import unittest
from unittest.mock import MagicMock, patch, mock_open
from layers.silver import SilverLayer

class TestSilverErrors(unittest.TestCase):

    @patch('layers.silver.MinioClient')
    @patch('layers.silver.LLMClient')
    def test_llm_connection_error(self, mock_llm, mock_minio):
        mock_minio_instance = mock_minio.return_value
        mock_minio_instance.list_objects.return_value = [MagicMock(object_name='test.txt')]
        
        mock_llm_instance = mock_llm.return_value
        mock_llm_instance.generate.side_effect = Exception("LLM Down")
        
        with patch('builtins.open', mock_open(read_data="data")):
            layer = SilverLayer()
            metrics = layer.extract_with_llm()
            
        # Should fail to extract but not crash
        self.assertEqual(metrics['extracted'], 0)

    @patch('layers.silver.MinioClient')
    @patch('layers.silver.LLMClient')
    def test_llm_invalid_json(self, mock_llm, mock_minio):
        mock_minio_instance = mock_minio.return_value
        mock_minio_instance.list_objects.return_value = [MagicMock(object_name='test.txt')]
        mock_minio_instance.file_exists.return_value = False
        
        mock_llm_instance = mock_llm.return_value
        mock_llm_instance.generate.return_value = "Not a JSON"
        
        with patch('builtins.open', mock_open(read_data="data")):
            layer = SilverLayer()
            metrics = layer.extract_with_llm()
            
        # Should handle invalid JSON (clean_llm_json returns empty dict) and proceed
        # In our implementation, we save whatever we get if it's a dict, empty dict is valid JSON
        self.assertEqual(metrics['extracted'], 1) 
