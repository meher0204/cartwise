"""Conservative matching for normalized catalog records.

A match requires compatible brands (when supplied), identical canonical pack sizes,
and the same identifying name tokens. This deliberately prefers a missed match over
claiming that two different pack sizes or products are equivalent.
"""
import re


def clean_text(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", str(text or "").lower())).strip()


_SIZE_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(millilitres?|milliliters?|ml|litres?|liters?|ltr|l|kilograms?|kg|grams?|g|pieces?|pcs?|pc|units?)\b",
    re.IGNORECASE,
)


def normalize_pack_size(pack_size):
    """Return a canonical (unit, amount) pair, e.g. 1 kg -> ('g', 1000)."""
    text = clean_text(pack_size)
    match = _SIZE_RE.search(text)
    if not match:
        return None

    amount = float(match.group(1))
    unit = match.group(2).lower()

    if unit in {"l", "ltr", "litre", "litres", "liter", "liters"}:
        return ("ml", amount * 1000)
    if unit in {"kg", "kilogram", "kilograms"}:
        return ("g", amount * 1000)
    if unit in {"g", "gram", "grams"}:
        return ("g", amount)
    if unit in {"ml", "millilitre", "millilitres", "milliliter", "milliliters"}:
        return ("ml", amount)
    if unit in {"pc", "pcs", "piece", "pieces", "unit", "units"}:
        return ("pc", amount)
    return None


def normalize_name(name):
    """Return identifying name tokens after removing generic packaging words."""
    removable_words = {"tetra", "pack", "fresh"}
    return {
        word for word in clean_text(name).split()
        if word not in removable_words
    }


def products_match(product1, product2):
    """Return True only when brand, pack size and identifying name agree."""
    if not isinstance(product1, dict) or not isinstance(product2, dict):
        return False

    brand1 = clean_text(product1.get("brand"))
    brand2 = clean_text(product2.get("brand"))
    if brand1 and brand2 and brand1 != brand2:
        return False
    if bool(brand1) != bool(brand2):
        return False

    pack1 = normalize_pack_size(product1.get("pack_size"))
    pack2 = normalize_pack_size(product2.get("pack_size"))
    if pack1 is None or pack1 != pack2:
        return False

    name1 = normalize_name(product1.get("name"))
    name2 = normalize_name(product2.get("name"))
    return bool(name1) and name1 == name2
