import pytest
from src.etl_utils import clean_price, filter_high_value_orders


class TestCleanPrice:
    def test_clean_price_with_dollar_and_commas(self):
        # Arrange
        price_str = "$1,200.50"

        # Act
        result = clean_price(price_str)

        # Assert
        assert result == 1200.50

    def test_clean_price_with_plain_number(self):
        # Arrange
        price_str = "50"

        # Act
        result = clean_price(price_str)

        # Assert
        assert result == 50.0

    def test_clean_price_with_none(self):
        # Arrange
        price_str = None

        # Act
        result = clean_price(price_str)

        # Assert
        assert result == 0.0

    def test_clean_price_with_empty_string(self):
        # Arrange
        price_str = ""

        # Act
        result = clean_price(price_str)

        # Assert
        assert result == 0.0

    def test_clean_price_with_whitespace(self):
        # Arrange
        price_str = "  $ 1,200.50  "

        # Act
        result = clean_price(price_str)

        # Assert
        assert result == 1200.50


class TestFilterHighValueOrders:
    def test_filter_high_value_orders_with_mixed_orders(self):
        # Arrange
        orders = [
            {"id": 1, "value": 50},   # abaixo do threshold
            {"id": 2, "value": 100},  # igual ao threshold
            {"id": 3, "value": 150},  # acima do threshold
        ]
        threshold = 100

        # Act
        result = filter_high_value_orders(orders, threshold=threshold)

        # Assert
        assert len(result) == 1
        assert result[0]["id"] == 3
        assert result[0]["value"] == 150

    def test_filter_high_value_orders_empty_list(self):
        # Arrange
        orders = []
        threshold = 100

        # Act
        result = filter_high_value_orders(orders, threshold=threshold)

        # Assert
        assert result == []
