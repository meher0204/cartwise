
import json
from app.product_normalizer import normalize_product

# Load Blinkit data
with open("data/blinkit_raw.json", encoding="utf-8") as file:
    blinkit_products = json.load(file)

# Load Zepto data
with open("zepto_products.json", encoding="utf-8") as file:
    zepto_products = json.load(file)

# Normalize both datasets
blinkit_normalized = [
    normalize_product(product, "blinkit")
    for product in blinkit_products
]

zepto_normalized = [
    normalize_product(product, "zepto")
    for product in zepto_products
]

# Combine them
all_products = blinkit_normalized + zepto_normalized

# Save combined data
with open("data/combined_products.json", "w", encoding="utf-8") as file:
    json.dump(all_products, file, indent=2, ensure_ascii=False)

print("Blinkit products:", len(blinkit_normalized))
print("Zepto products:", len(zepto_normalized))
print("Combined products:", len(all_products))
print("\nSaved to data/combined_products.json")
