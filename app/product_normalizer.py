
def normalize_product(product, platform):
    """Convert platform-specific product data into a common format."""

    name = product.get("name", "").strip()
    brand = product.get("brand", "").strip()

    price = product.get("sellingPrice")
    if price is None:
        price = product.get("price")

    mrp = product.get("mrp")

    pack_size = product.get("packSize")
    if not pack_size:
        pack_size = product.get("unit", "")

    quantity = product.get("availableQuantity")
    if quantity is None:
        quantity = product.get("inventory")

    return {
        "platform": platform.lower(),
        "product_id": (
            product.get("variantId")
            or product.get("productId")
            or product.get("id")
        ),
        "name": name,
        "brand": brand,
        "pack_size": pack_size,
        "price": float(price) if price is not None else None,
        "mrp": float(mrp) if mrp is not None else None,
        "in_stock": bool(product.get("inStock", True)),
        "quantity_available": quantity,
        "discount_percent": product.get("discountPercent", 0),
        "product_url": product.get("productUrl") or product.get("url"),
        "image_url": product.get("imageUrl") or (
            product.get("images", [None])[0]
        ),
        "source_query": (
            product.get("sourceQuery") or product.get("query")
        ),
        "location": product.get("location"),
        "scraped_at": product.get("scrapedAt"),
    }
