from app.product_normalizer import normalize_product
from app.product_matcher import normalize_pack_size, products_match
from app.price_comparator import compare_prices


def test_normalizer_handles_missing_and_malformed_prices():
    product = normalize_product(
        {"name": "Milk", "sellingPrice": "not available", "images": []},
        "Zepto",
    )
    assert product["price"] is None
    assert product["image_url"] is None
    assert product["platform"] == "zepto"


def test_normalizer_handles_currency_and_false_stock_string():
    product = normalize_product(
        {"name": "Milk", "sellingPrice": "₹1,200", "inStock": "false"},
        "Blinkit",
    )
    assert product["price"] == 1200
    assert product["in_stock"] is False


def test_pack_sizes_are_compared_in_base_units():
    assert normalize_pack_size("1 kg") == normalize_pack_size("1000 g")
    assert normalize_pack_size("1 L") == normalize_pack_size("1000 ml")
    assert normalize_pack_size("6 pcs") == ("pc", 6)


def test_products_match_same_product_and_pack():
    a = {"brand": "Amul", "name": "Amul Taaza Milk", "pack_size": "1 L"}
    b = {"brand": "Amul", "name": "Amul Taaza Milk", "pack_size": "1000 ml"}
    assert products_match(a, b)


def test_products_do_not_match_different_sizes_or_brands():
    base = {"brand": "Amul", "name": "Amul Taaza Milk", "pack_size": "500 ml"}
    wrong_size = {**base, "pack_size": "1 L"}
    wrong_brand = {**base, "brand": "Mother Dairy"}
    assert not products_match(base, wrong_size)
    assert not products_match(base, wrong_brand)


def test_products_do_not_match_when_brand_missing_on_only_one_side():
    a = {"brand": "Amul", "name": "Taaza Milk", "pack_size": "500 ml"}
    b = {"name": "Taaza Milk", "pack_size": "500 ml"}
    assert not products_match(a, b)


def test_comparator_does_not_treat_missing_price_as_zero():
    a = {"name": "Milk", "platform": "blinkit", "price": None, "in_stock": True}
    b = {"name": "Milk", "platform": "zepto", "price": 42, "in_stock": True}
    result = compare_prices(a, b)
    assert result["cheapest_platform"] == "zepto"
    assert result["cheapest_price"] == 42
    assert result["savings"] == 0


def test_comparator_reports_unavailable_when_both_prices_missing():
    a = {"name": "Milk", "platform": "blinkit", "price": None}
    b = {"name": "Milk", "platform": "zepto", "price": None}
    result = compare_prices(a, b)
    assert result["status"] == "unavailable"
    assert result["cheapest_price"] is None
