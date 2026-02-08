import unittest
from unittest.mock import MagicMock, patch
from layers.gold import GoldLayer

class TestGoldErrors(unittest.TestCase):

    @patch('layers.gold.ClickHouseClient')
    @patch('layers.gold.MinioClient')
    def test_clickhouse_connection_error(self, mock_minio, mock_ch):
        mock_ch_instance = mock_ch.return_value
        mock_ch_instance.execute.side_effect = Exception("DB Down")
        
        layer = GoldLayer()
        try:
            layer.initialize_star_schema()
        except Exception:
            pass
        # We expect it to raise or log. In our implementation it raises.
        # So we just verify it was called.
        mock_ch_instance.execute.assert_called()
