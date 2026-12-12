
import re


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    return " ".join(text.split())


def normalize_pack_size(pack_size):
    """Extract quantity and convert it to a standard unit."""

    text = clean_text(pack_size)

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(ml|millilitre|milliliter|ltr|litre|liter|l|kg|g|gram|grams)\b",
        text
    )

    if not match:
        return None

    quantity = float(match.group(1))
    unit = match.group(2)

    if unit in ("ltr", "litre", "liter", "l"):
        return ("ml", quantity * 1000)

    if unit in ("kg",):
        return ("g", quantity * 1000)

    if unit in ("gram", "grams"):
        unit = "g"

    if unit in ("millilitre", "milliliter"):
        unit = "ml"

    return (unit, quantity)


def normalize_name(name):
    """Remove packaging words that don't identify the product."""

    text = clean_text(name)

    removable_words = {
        "tetra", "pack", "fresh"
    }

    words = [
        word for word in text.split()
        if word not in removable_words
    ]

    return set(words)


def products_match(product1, product2):

    # Brands must match
    brand1 = clean_text(product1.get("brand", ""))
    brand2 = clean_text(product2.get("brand", ""))

    if not brand1 or brand1 != brand2:
        return False

    # Pack sizes must match
    pack1 = normalize_pack_size(product1.get("pack_size", ""))
    pack2 = normalize_pack_size(product2.get("pack_size", ""))

    if pack1 is None or pack1 != pack2:
        return False

    # Product names must contain the same identifying words
    name1 = normalize_name(product1.get("name", ""))
    name2 = normalize_name(product2.get("name", ""))

    return name1 == name2
