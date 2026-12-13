"""Compare prices for two records that have already been matched."""


def _valid_price(product):
    if not product.get("in_stock", True):
        return None
    value = product.get("price")
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None
    return price if price >= 0 else None


def compare_prices(product1, product2):
    """Compare two matched products without treating missing prices as zero."""
    price1 = _valid_price(product1)
    price2 = _valid_price(product2)

    available = []
    if price1 is not None:
        available.append((product1, price1))
    if price2 is not None:
        available.append((product2, price2))

    if not available:
        return {
            "product_name": product1.get("name", "Unknown product"),
            "status": "unavailable",
            "cheapest_platform": None,
            "cheapest_price": None,
            "savings": 0,
            "savings_percent": 0,
            "platform_prices": {},
        }

    cheapest_product, cheapest_price = min(available, key=lambda entry: entry[1])
    highest_price = max(price for _, price in available)
    savings = round(highest_price - cheapest_price, 2)

    return {
        "product_name": product1.get("name", "Unknown product"),
        "status": "available",
        "cheapest_platform": cheapest_product.get("platform"),
        "cheapest_price": cheapest_price,
        "savings": savings,
        "savings_percent": round(savings / highest_price * 100, 2) if highest_price else 0,
        "platform_prices": {
            product.get("platform", "unknown"): price
            for product, price in available
        },
    }
