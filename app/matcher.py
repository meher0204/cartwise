"""Pick the best equivalent product for a requested item from an app's search results."""
from __future__ import annotations

from typing import Optional

from rapidfuzz import fuzz

from .models import ItemRequest, Match, Product
from .normalizer import clean_name, strip_size

MIN_SCORE = 70      # below this a candidate is considered a different product
TIE_WINDOW = 5      # candidates within this many points of the best score count as "equally good"


def _same_size(a, b, tolerance: float = 0.02) -> bool:
    if a is None or b is None:
        return True  # can't verify, don't reject
    if a.unit != b.unit:
        return False
    return abs(a.value - b.value) <= tolerance * max(a.value, b.value)


def score(request: ItemRequest, product: Product) -> float:
    candidate = clean_name(strip_size(product.name))
    return fuzz.token_set_ratio(request.query, candidate)


def pick_best(request: ItemRequest, candidates: list[Product]) -> Optional[Match]:
    """Return the best in-stock candidate that matches name and (if given) size.
    Among near-equal name matches, the cheapest wins. Returns None if nothing fits."""
    scored: list[Match] = []
    for p in candidates:
        if not p.in_stock:
            continue
        if request.size is not None and not _same_size(request.size, p.size):
            continue
        s = score(request, p)
        if s >= MIN_SCORE:
            scored.append(Match(request=request, product=p, score=s))
    if not scored:
        return None
    best = max(m.score for m in scored)
    close = [m for m in scored if m.score >= best - TIE_WINDOW]
    return min(close, key=lambda m: m.product.price)
