# Quick-commerce price comparator

Give it a shopping list and a pincode; it tells you which app (Blinkit, Zepto, BigBasket)
gives the cheapest total once delivery/handling/small-cart fees are counted, and whether
splitting the order across apps would be cheaper still.

## Run it (mock data, works offline)

```bash
pip install -r requirements.txt
python cli.py --items "2 x Amul Taaza Milk 500ml, Tata Salt 1kg, Eggs 6 pcs, Onion 1kg" --pincode 632001
pytest
```

Prices and fees in `app/adapters/mock.py` are **fake placeholders**.

## How it works

```
list text -> normalizer -> adapters (one per app) -> matcher -> cart + fees -> ranker (+ split-order)
```

| File | Job |
|---|---|
| `app/normalizer.py` | Parses "2 x Amul Taaza Milk 500ml" into count, name, size (kg -> g, l -> ml) |
| `app/matcher.py` | Fuzzy-matches names, requires same pack size, ignores out-of-stock, picks cheapest near-equal match |
| `app/compare.py` | Runs every app, prices carts with fees, ranks (complete carts first), finds the best split order |
| `app/adapters/base.py` | The interface every app adapter implements: `search()` and `fees()` |
| `app/adapters/live.py` | **Stubs for Blinkit, Zepto, BigBasket. This is where your work is.** |
| `cli.py` | Command-line front end |

A failing adapter is reported and skipped; it doesn't break the comparison.

## Next steps

1. **Implement one live adapter** (`app/adapters/live.py`). The module docstring has the
   DevTools workflow. Save a sample response in `tests/fixtures/` and test the parser against it.
2. Pass real location (pincode, lat/lng) since prices and stock are per dark store.
3. Read real fees from each app's cart instead of hardcoding.
4. Add a cache (SQLite/Redis, 10-15 min TTL) so repeated lookups don't hit the apps.
5. Put a UI on it (Streamlit for speed, or FastAPI + React).

## Caution

These apps have no public price APIs. Check each site's terms of use and robots.txt, keep
request rates low, and get the legal side sorted before making this public or commercial.
