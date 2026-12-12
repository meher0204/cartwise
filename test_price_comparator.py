
import json

from app.product_matcher import products_match
from app.price_comparator import compare_prices

with open("data/combined_products.json", encoding="utf-8") as file:
    products = json.load(file)

matches = []

for i in range(len(products)):
    for j in range(i + 1, len(products)):

        product1 = products[i]
        product2 = products[j]

        if product1["platform"] == product2["platform"]:
            continue

        if products_match(product1, product2):
            matches.append((product1, product2))


print("PRICE COMPARISON RESULTS")
print("=" * 45)

for product1, product2 in matches:

    result = compare_prices(product1, product2)

    print("\nProduct:", result["product_name"])
    print("Platform prices:", result.get("platform_prices", {}))
    print("Cheapest platform:", result["cheapest_platform"])
    print("Cheapest price: ₹", result["cheapest_price"])
    print("Savings: ₹", result["savings"])
    print("Savings percentage:", result["savings_percent"], "%")
