"""Pick the best equivalent product for a requested item from an app's search results."""
from __future__ import annotations

from typing import Optional

from rapidfuzz import fuzz

from .models import ItemRequest, Match, Product
from .normalizer import clean_name, strip_size

MIN_SCORE = 70
TIE_WINDOW = 5


def _same_size(a, b, tolerance: float = 0.02) -> bool:
    # If the shopper specified a size, an unknown candidate size is not a safe match.
    if a is None or b is None:
        return a is None and b is None
    if a.unit != b.unit:
        return False
    return abs(a.value - b.value) <= tolerance * max(a.value, b.value)


def score(request: ItemRequest, product: Product) -> float:
    candidate = clean_name(strip_size(product.name))
    return fuzz.token_set_ratio(request.query, candidate)


def pick_best(request: ItemRequest, candidates: list[Product]) -> Optional[Match]:
    """Return the best in-stock candidate with a verifiable requested pack size."""
    scored: list[Match] = []
    for product in candidates:
        if not product.in_stock:
            continue
        if request.size is not None:
            if product.size is None or not _same_size(request.size, product.size):
                continue
        candidate_score = score(request, product)
        if candidate_score >= MIN_SCORE:
            scored.append(Match(request=request, product=product, score=candidate_score))
    if not scored:
        return None
    best = max(match.score for match in scored)
    close = [match for match in scored if match.score >= best - TIE_WINDOW]
    return min(close, key=lambda match: match.product.price)
