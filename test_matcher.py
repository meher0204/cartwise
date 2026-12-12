
import json
from app.product_matcher import products_match

with open("data/combined_products.json", encoding="utf-8") as file:
    products = json.load(file)

matches = []

for i in range(len(products)):
    for j in range(i + 1, len(products)):

        product1 = products[i]
        product2 = products[j]

        # Only compare products from different platforms
        if product1["platform"] == product2["platform"]:
            continue

        if products_match(product1, product2):
            matches.append((product1, product2))

print("Total matched product pairs:", len(matches))

for product1, product2 in matches:
    print("\nProduct:", product1["name"])
    print("Blinkit price: ₹", product1["price"])
    print("Zepto price: ₹", product2["price"])
