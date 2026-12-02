"""Turn free-text list lines like '2 x Amul Taaza Milk 500ml' into ItemRequest objects,
and parse pack sizes out of product names ('Toned Milk Pouch 500 ml')."""
from __future__ import annotations

import re
from typing import Optional

from .models import ItemRequest, Size

_UNIT_TO_BASE = {
    "kg": ("g", 1000), "g": ("g", 1), "gm": ("g", 1), "gms": ("g", 1), "gram": ("g", 1), "grams": ("g", 1),
    "l": ("ml", 1000), "ltr": ("ml", 1000), "litre": ("ml", 1000), "liter": ("ml", 1000), "litres": ("ml", 1000),
    "ml": ("ml", 1),
    "pc": ("pc", 1), "pcs": ("pc", 1), "piece": ("pc", 1), "pieces": ("pc", 1),
    "unit": ("pc", 1), "units": ("pc", 1),
}

# optional "6 x" multiplier, number, unit
_SIZE_RE = re.compile(
    r"(?:(\d+)\s*[x×]\s*)?(\d+(?:\.\d+)?)\s*(kg|gms?|grams?|g|ltr|litres?|liters?|l|ml|pcs?|pieces?|units?)\b",
    re.IGNORECASE,
)
_LEADING_COUNT_RE = re.compile(r"^\s*(\d+)\s*(?:[x×]|nos|pcs|packs?)?\s+(?=\D)", re.IGNORECASE)


def parse_size(text: str) -> Optional[Size]:
    """Find the first pack size in `text`. '1 kg' -> 1000 g, '6 x 100g' -> 600 g."""
    m = _SIZE_RE.search(text)
    if not m:
        return None
    multiplier = int(m.group(1)) if m.group(1) else 1
    amount = float(m.group(2))
    unit, factor = _UNIT_TO_BASE[m.group(3).lower()]
    return Size(value=multiplier * amount * factor, unit=unit)


def strip_size(text: str) -> str:
    return _SIZE_RE.sub(" ", text)


def clean_name(text: str) -> str:
    text = re.sub(r"[^\w\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def parse_item(line: str) -> ItemRequest:
    """'2 x Amul Taaza Milk 500ml' -> count=2, query='amul taaza milk', size=500 ml."""
    raw = line.strip()
    count = 1
    work = raw
    m = _LEADING_COUNT_RE.match(work)
    # Only treat a leading number as a count if it isn't actually the size ("500 ml milk").
    if m and not _SIZE_RE.match(work):
        count = int(m.group(1))
        work = work[m.end():]
    size = parse_size(work)
    query = clean_name(strip_size(work))
    return ItemRequest(raw=raw, query=query, count=count, size=size)


def parse_list(text: str) -> list[ItemRequest]:
    """Accepts newline- or comma-separated items."""
    parts = re.split(r"[\n,;]+", text)
    return [parse_item(p) for p in parts if p.strip()]
