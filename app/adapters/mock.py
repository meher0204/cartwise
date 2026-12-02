"""Mock adapters with made-up prices so the whole pipeline can run offline.
All prices and fees here are FAKE placeholders for development and tests."""
from __future__ import annotations

from ..matcher import MIN_SCORE  # noqa: F401  (kept to show the shared threshold)
from ..models import Fees, Product, Size
from ..normalizer import parse_size
from .base import AppAdapter, Location

# (name, price, mrp, in_stock)
_CATALOGS: dict[str, list[tuple[str, float, float, bool]]] = {
    "Blinkit": [
        ("Amul Taaza Toned Milk Pouch 500 ml", 29, 29, True),
        ("Amul Taaza Toned Milk Pouch 1 l", 56, 56, True),
        ("Harvest Gold White Bread 400 g", 45, 50, True),
        ("Farm Eggs Pack 6 pcs", 66, 72, True),
        ("Tata Salt 1 kg", 28, 30, True),
        ("Aashirvaad Atta 5 kg", 265, 290, True),
        ("Banana Robusta 1 kg", 58, 65, True),
        ("Onion 1 kg", 38, 45, False),
    ],
    "Zepto": [
        ("Amul Taaza Milk 500 ml", 28, 29, True),
        ("Amul Taaza Milk 1 l", 55, 56, True),
        ("Harvest Gold Bread White 400 g", 46, 50, True),
        ("Eggs 6 pcs Farm Fresh", 62, 72, True),
        ("Tata Salt Iodised 1 kg", 27, 30, True),
        ("Aashirvaad Whole Wheat Atta 5 kg", 272, 290, True),
        ("Banana 1 kg", 60, 65, True),
        ("Onion 1 kg", 36, 45, True),
    ],
    "BigBasket": [
        ("Amul Taaza Toned Milk 500 ml", 29, 29, True),
        ("Amul Taaza Toned Milk 1 l", 56, 56, True),
        ("English Oven Sandwich Bread 400 g", 44, 50, True),
        ("Farm Eggs 6 pcs", 64, 72, True),
        ("Tata Salt 1 kg", 26, 30, True),
        ("Aashirvaad Atta 5 kg", 258, 290, True),
        ("Banana Robusta 1 kg", 55, 65, True),
        ("Onion 1 kg", 37, 45, True),
    ],
}

_FEES: dict[str, Fees] = {
    "Blinkit": Fees(delivery_fee=25, handling_fee=4, small_cart_fee=0, small_cart_threshold=0, free_delivery_above=199),
    "Zepto": Fees(delivery_fee=30, handling_fee=5, small_cart_fee=15, small_cart_threshold=99, free_delivery_above=249),
    "BigBasket": Fees(delivery_fee=30, handling_fee=0, small_cart_fee=0, small_cart_threshold=0, free_delivery_above=300),
}


class MockAdapter(AppAdapter):
    def __init__(self, name: str):
        self.name = name

    def search(self, query: str, location: Location) -> list[Product]:
        # Real adapters would hit the app. Mock returns the whole catalog and lets the
        # matcher do the filtering, which is also how a noisy real search behaves.
        return [
            Product(app=self.name, name=n, price=p, mrp=m, size=parse_size(n), in_stock=s)
            for n, p, m, s in _CATALOGS[self.name]
        ]

    def fees(self, location: Location) -> Fees:
        return _FEES[self.name]


def mock_adapters() -> list[AppAdapter]:
    return [MockAdapter(n) for n in _CATALOGS]
