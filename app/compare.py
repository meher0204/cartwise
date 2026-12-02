"""Core pipeline: parse list -> search each app -> match -> price the cart -> rank."""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field

from .adapters.base import AppAdapter, Location
from .matcher import pick_best
from .models import CartResult, ItemRequest, Match

MAX_BRUTE_FORCE = 200_000  # cap on assignments tried for the split-order search


@dataclass
class Comparison:
    carts: list[CartResult]                     # one per app, sorted best-first
    split_plan: "SplitPlan | None" = None       # only set when splitting beats the best single app
    errors: dict[str, str] = field(default_factory=dict)


@dataclass
class SplitPlan:
    carts: list[CartResult]
    total: float
    savings_vs_best_single: float


def build_cart(adapter: AppAdapter, items: list[ItemRequest], location: Location,
               matches_by_item: dict[int, Match | None]) -> CartResult:
    cart = CartResult(app=adapter.name)
    for i, item in enumerate(items):
        m = matches_by_item.get(i)
        if m is None:
            cart.missing.append(item)
        else:
            cart.matches.append(m)
    cart.fees = adapter.fees(location).total_for(cart.subtotal)
    return cart


def rank_carts(carts: list[CartResult]) -> list[CartResult]:
    """Complete carts first (cheapest first), then incomplete ones (fewest missing, then cheapest)."""
    return sorted(carts, key=lambda c: (len(c.missing), c.total))


def _split_search(adapters, items, location, per_app_matches) -> SplitPlan | None:
    """Find the cheapest way to divide items across apps, counting each used app's fees.
    Brute force when small, greedy (cheapest item price) otherwise."""
    n_apps = len(adapters)
    options: list[list[int]] = []  # for each item, indices of apps that can supply it
    for i in range(len(items)):
        opts = [a for a in range(n_apps) if per_app_matches[a].get(i) is not None]
        if not opts:
            return None  # item unavailable everywhere; no complete plan exists
        options.append(opts)

    def cost(assign: tuple[int, ...]) -> float:
        subtotals = [0.0] * n_apps
        for i, a in enumerate(assign):
            subtotals[a] += per_app_matches[a][i].line_total
        return sum(subtotals[a] + adapters[a].fees(location).total_for(subtotals[a])
                   for a in range(n_apps) if subtotals[a] > 0)

    space = 1
    for o in options:
        space *= len(o)
    if space <= MAX_BRUTE_FORCE:
        best = min(itertools.product(*options), key=cost)
    else:
        best = tuple(min(o, key=lambda a, i=i: per_app_matches[a][i].line_total)
                     for i, o in enumerate(options))

    carts = []
    for a in range(n_apps):
        idx = [i for i, x in enumerate(best) if x == a]
        if idx:
            carts.append(build_cart(adapters[a], items, location,
                                    {i: per_app_matches[a][i] if i in idx else None for i in range(len(items))}))
    # build_cart marks non-assigned items as missing; for a split plan they're just elsewhere.
    for c in carts:
        c.missing = []
    return SplitPlan(carts=carts, total=sum(c.total for c in carts), savings_vs_best_single=0.0)


def compare(items: list[ItemRequest], adapters: list[AppAdapter], location: Location) -> Comparison:
    per_app_matches: list[dict[int, Match | None]] = []
    errors: dict[str, str] = {}
    live: list[AppAdapter] = []

    for adapter in adapters:
        try:
            matches = {i: pick_best(item, adapter.search(item.query, location))
                       for i, item in enumerate(items)}
            adapter.fees(location)  # fail early if fees can't be read
        except Exception as e:  # one broken app must not take down the comparison
            errors[adapter.name] = f"{type(e).__name__}: {e}"
            continue
        live.append(adapter)
        per_app_matches.append(matches)

    carts = rank_carts([build_cart(a, items, location, m) for a, m in zip(live, per_app_matches)])
    result = Comparison(carts=carts, errors=errors)

    if len(live) > 1:
        plan = _split_search(live, items, location, per_app_matches)
        complete = [c for c in carts if c.complete]
        if plan and complete and plan.total < complete[0].total and len(plan.carts) > 1:
            plan.savings_vs_best_single = complete[0].total - plan.total
            result.split_plan = plan
    return result
