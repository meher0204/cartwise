from app.adapters.base import AppAdapter, Location
from app.adapters.mock import mock_adapters
from app.compare import compare
from app.matcher import pick_best
from app.models import Fees, Product, Size
from app.normalizer import parse_item, parse_list, parse_size


def test_parse_size_units():
    assert parse_size("Tata Salt 1 kg") == Size(1000, "g")
    assert parse_size("Milk 500ml") == Size(500, "ml")
    assert parse_size("Milk 1.5 L") == Size(1500, "ml")
    assert parse_size("Eggs 6 pcs") == Size(6, "pc")
    assert parse_size("Biscuits 6 x 100g") == Size(600, "g")
    assert parse_size("Bread") is None


def test_parse_item_count_and_size():
    r = parse_item("2 x Amul Taaza Milk 500ml")
    assert r.count == 2 and r.query == "amul taaza milk" and r.size == Size(500, "ml")


def test_leading_size_is_not_a_count():
    r = parse_item("500 ml milk")
    assert r.count == 1 and r.size == Size(500, "ml")


def test_parse_list_separators():
    assert len(parse_list("milk, bread\neggs; salt")) == 4


def test_matcher_respects_size_and_stock():
    req = parse_item("Amul Taaza Milk 500ml")
    cands = [
        Product("X", "Amul Taaza Toned Milk 1 l", 56, size=Size(1000, "ml")),
        Product("X", "Amul Taaza Toned Milk 500 ml", 29, size=Size(500, "ml"), in_stock=False),
        Product("X", "Amul Taaza Milk 500 ml", 30, size=Size(500, "ml")),
    ]
    m = pick_best(req, cands)
    assert m and m.product.price == 30


def test_matcher_rejects_unrelated():
    assert pick_best(parse_item("Tata Salt 1kg"), [Product("X", "Banana Robusta 1 kg", 50, size=Size(1000, "g"))]) is None


def test_fees():
    f = Fees(delivery_fee=30, handling_fee=5, small_cart_fee=15, small_cart_threshold=99, free_delivery_above=249)
    assert f.total_for(50) == 5 + 30 + 15
    assert f.total_for(150) == 35
    assert f.total_for(300) == 5
    assert f.total_for(0) == 0


def test_end_to_end_mock():
    items = parse_list("2 x Amul Taaza Milk 500ml, Tata Salt 1kg, Eggs 6 pcs, Onion 1kg")
    res = compare(items, mock_adapters(), Location("632001"))
    assert len(res.carts) == 3
    # Blinkit is out of stock on onion, so it must rank behind the complete carts
    assert res.carts[-1].app == "Blinkit" and not res.carts[-1].complete
    totals = [c.total for c in res.carts if c.complete]
    assert totals == sorted(totals)


def test_broken_adapter_does_not_break_comparison():
    class Broken(AppAdapter):
        name = "Broken"
        def search(self, q, loc): raise RuntimeError("blocked")
        def fees(self, loc): return Fees()

    items = parse_list("Tata Salt 1kg")
    res = compare(items, mock_adapters() + [Broken()], Location("632001"))
    assert "Broken" in res.errors and len(res.carts) == 3



def test_matcher_rejects_candidate_with_unknown_size_when_size_was_requested():
    request = parse_item("Amul Taaza Milk 500ml")
    candidate = Product("X", "Amul Taaza Milk", 25, size=None)
    assert pick_best(request, [candidate]) is None


def test_matcher_allows_unknown_size_when_request_did_not_specify_size():
    request = parse_item("Amul Taaza Milk")
    candidate = Product("X", "Amul Taaza Milk", 25, size=None)
    assert pick_best(request, [candidate]) is not None
