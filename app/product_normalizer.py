"""Normalize raw catalog records into a stable, platform-neutral dictionary."""


def _as_price(value):
    if value is None or value == "":
        return None
    if isinstance(value, str):
        value = value.replace(",", "").replace("₹", "").strip()
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number >= 0 else None


def _first_image(product):
    images = product.get("images")
    if isinstance(images, list):
        return images[0] if images else None
    if isinstance(images, str):
        return images or None
    return product.get("imageUrl")


def _as_bool(value, default=True):
    if value is None:
        return default
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"false", "0", "no", "out of stock", "unavailable"}:
            return False
        if normalized in {"true", "1", "yes", "in stock", "available"}:
            return True
    return bool(value)


def normalize_product(product, platform):
    """Convert a raw platform product into the shared catalog shape.

    Missing or malformed prices become None; they are never silently converted to 0.
    """
    if not isinstance(product, dict):
        raise TypeError("product must be a dictionary")

    name = str(product.get("name") or "").strip()
    brand = str(product.get("brand") or "").strip()

    price = _as_price(
        product.get("sellingPrice")
        if product.get("sellingPrice") is not None
        else product.get("price")
    )
    mrp = _as_price(product.get("mrp"))

    pack_size = product.get("packSize") or product.get("unit") or ""
    quantity = product.get("availableQuantity")
    if quantity is None:
        quantity = product.get("inventory")

    return {
        "platform": str(platform).strip().lower(),
        "product_id": (
            product.get("variantId")
            or product.get("productId")
            or product.get("id")
        ),
        "name": name,
        "brand": brand,
        "pack_size": str(pack_size).strip(),
        "price": price,
        "mrp": mrp,
        "in_stock": _as_bool(product.get("inStock"), default=True),
        "quantity_available": quantity,
        "discount_percent": product.get("discountPercent", 0),
        "product_url": product.get("productUrl") or product.get("url"),
        "image_url": _first_image(product),
        "source_query": product.get("sourceQuery") or product.get("query"),
        "location": product.get("location"),
        "scraped_at": product.get("scrapedAt"),
    }
