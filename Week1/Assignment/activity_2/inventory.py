
import csv
from pathlib import Path
from uuid import uuid4
from decimal import Decimal
from fastapi import HTTPException


CSV_FILE = Path(__file__).resolve().with_name("inventory.csv")

HEADERS = [
    "product_id",
    "product_name",
    "category",
    "unit_price",
    "quantity",
    "reorder_level"
]


# 1. Initialize CSV
def initialize_csv():
    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=HEADERS)
            writer.writeheader()


# 2. Read products from CSV
def read_products():
    with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        products = list(reader)

    for product in products:
        product["unit_price"] = Decimal(product["unit_price"])
        product["quantity"] = int(product["quantity"])
        product["reorder_level"] = int(product["reorder_level"])

    return products


# 3. Save products to CSV
def save_products(products):
    temp_file = CSV_FILE.with_suffix(".tmp")

    with temp_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(products)

    temp_file.replace(CSV_FILE)


# 4. Find a specific product
def find_product(products, product_id):
    for product in products:
        if product["product_id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )


# 5. Validate business rules
def validate_product(data, products, current=None):

    if not data["product_name"].strip():
        raise HTTPException(
            status_code=422,
            detail="Product name cannot be empty"
        )

    if not data["category"].strip():
        raise HTTPException(
            status_code=422,
            detail="Category cannot be empty"
        )

    if data["unit_price"] <= 0:
        raise HTTPException(
            status_code=422,
            detail="Unit price must be greater than zero"
        )

    if data["quantity"] < 0:
        raise HTTPException(
            status_code=422,
            detail="Quantity cannot be negative"
        )

    if data["reorder_level"] < 0:
        raise HTTPException(
            status_code=422,
            detail="Reorder level cannot be negative"
        )

    # Check duplicate product name
    for product in products:

        if current is not None:
            if product["product_id"] == current["product_id"]:
                continue

        if product["product_name"].lower() == data["product_name"].lower():
            raise HTTPException(
                status_code=409,
                detail="Product name already exists"
            )


# 6. GET all products with filters
def list_products(category=None, low_stock=None):
    products = read_products()
    result = []

    for product in products:

        if category is not None:
            if product["category"].lower() != category.lower():
                continue

        is_low_stock = (
            product["quantity"] <= product["reorder_level"]
        )

        if low_stock is not None:
            if is_low_stock != low_stock:
                continue

        result.append(product)

    return result


# 7. GET specific product
def get_product(product_id):
    products = read_products()

    return find_product(products, product_id)


# 8. POST - Create product
def create_product(data):
    products = read_products()

    new_product = data.copy()
    new_product["product_id"] = str(uuid4())

    validate_product(new_product, products)

    products.append(new_product)

    save_products(products)

    return new_product


# 9. PUT - Replace product details
def replace_product(product_id, data):
    products = read_products()

    current = find_product(products, product_id)

    updated = data.copy()
    updated["product_id"] = product_id

    validate_product(updated, products, current)

    current.update(updated)

    save_products(products)

    return current


# 10. PATCH - Update selected fields
def patch_product(product_id, changes):
    products = read_products()

    current = find_product(products, product_id)

    updated = current.copy()
    updated.update(changes)

    validate_product(updated, products, current)

    current.update(updated)

    save_products(products)

    return current


# 11. DELETE - Only when stock is zero
def delete_product(product_id):
    products = read_products()

    current = find_product(products, product_id)

    if current["quantity"] != 0:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete product while stock remains"
        )

    products.remove(current)

    save_products(products)


# 12. SELL - Reduce stock
def sell_product(product_id, quantity):
    products = read_products()

    current = find_product(products, product_id)

    if quantity <= 0:
        raise HTTPException(
            status_code=422,
            detail="Sale quantity must be positive"
        )

    if quantity > current["quantity"]:
        raise HTTPException(
            status_code=409,
            detail="Insufficient stock"
        )

    current["quantity"] = current["quantity"] - quantity

    total_amount = quantity * current["unit_price"]

    save_products(products)

    return {
        "product_id": product_id,
        "sold_quantity": quantity,
        "remaining_quantity": current["quantity"],
        "total_amount": total_amount
    }


# 13. RESTOCK - Increase stock
def restock_product(product_id, quantity):
    products = read_products()

    current = find_product(products, product_id)

    if quantity <= 0:
        raise HTTPException(
            status_code=422,
            detail="Restock quantity must be positive"
        )

    current["quantity"] = current["quantity"] + quantity

    save_products(products)

    return {
        "product_id": product_id,
        "added_quantity": quantity,
        "new_quantity": current["quantity"]
    }
