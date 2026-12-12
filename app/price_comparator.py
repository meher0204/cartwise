
def compare_prices(product1, product2):
    """Compare two matched products from different platforms."""

    available = [
        product for product in [product1, product2]
        if product.get("in_stock") and product.get("price") is not None
    ]

    if not available:
        return {
            "product_name": product1["name"],
            "status": "unavailable",
            "cheapest_platform": None,
            "cheapest_price": None,
            "savings": 0,
            "savings_percent": 0
        }

    cheapest = min(available, key=lambda p: p["price"])

    prices = [p["price"] for p in available]
    highest_price = max(prices)

    savings = round(highest_price - cheapest["price"], 2)

    savings_percent = (
        round((savings / highest_price) * 100, 2)
        if highest_price > 0 else 0
    )

    return {
        "product_name": product1["name"],
        "status": "available",
        "cheapest_platform": cheapest["platform"],
        "cheapest_price": cheapest["price"],
        "savings": savings,
        "savings_percent": savings_percent,
        "platform_prices": {
            product["platform"]: product["price"]
            for product in available
        }
    }
