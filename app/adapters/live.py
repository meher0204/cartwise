"""Stubs for the real apps. Implement ONE at a time, starting with whichever is easiest.

Suggested workflow for each app:
  1. Open the app's website in Chrome, set your pincode/location.
  2. DevTools -> Network tab -> Fetch/XHR. Search for an item and look at the request
     that returns the product list (JSON). Note the URL, headers, and what carries location
     (cookies, lat/lng headers, store id).
  3. Replicate that with httpx (or Playwright if it needs a real browser session).
  4. Map the JSON fields to Product(name, price, mrp, size, in_stock).
  5. Add a saved sample response under tests/fixtures/ and test your parser against it,
     so you notice when the app changes its format.

Before doing this, read each site's terms of use and robots.txt, keep request rates low,
and cache responses (see README).
"""
from __future__ import annotations

from ..models import Fees, Product
from .base import AppAdapter, Location


class BlinkitAdapter(AppAdapter):
    name = "Blinkit"

    def search(self, query: str, location: Location) -> list[Product]:
        raise NotImplementedError("TODO: implement Blinkit search (see module docstring)")

    def fees(self, location: Location) -> Fees:
        raise NotImplementedError("TODO: read delivery/handling/small-cart fees from the cart page")


class ZeptoAdapter(AppAdapter):
    name = "Zepto"

    def search(self, query: str, location: Location) -> list[Product]:
        raise NotImplementedError("TODO: implement Zepto search (see module docstring)")

    def fees(self, location: Location) -> Fees:
        raise NotImplementedError("TODO: read delivery/handling/small-cart fees from the cart page")


class BigBasketAdapter(AppAdapter):
    name = "BigBasket"

    def search(self, query: str, location: Location) -> list[Product]:
        raise NotImplementedError("TODO: implement BigBasket search (see module docstring)")

    def fees(self, location: Location) -> Fees:
        raise NotImplementedError("TODO: read delivery fee rules from the cart page")


def live_adapters() -> list[AppAdapter]:
    return [BlinkitAdapter(), ZeptoAdapter(), BigBasketAdapter()]
