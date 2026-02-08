def clean_price(price_str):
    """Removes $ and commas, returns float."""
    if not price_str:
        return 0.0
    clean = price_str.replace('$', '').replace(',', '')
    return float(clean)


def filter_high_value_orders(orders, threshold=100):
    """Returns only orders with value > threshold."""
    return [o for o in orders if o['value'] > threshold]
