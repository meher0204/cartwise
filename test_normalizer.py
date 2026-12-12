
import json
from app.product_normalizer import normalize_product

with open("zepto_products.json", encoding="utf-8") as file:
    products = json.load(file)

normalized = [
    normalize_product(product, "zepto")
    for product in products
]

print("Total normalized products:", len(normalized))
print("\nFirst normalized product:")

print(json.dumps(normalized[0], indent=2))
