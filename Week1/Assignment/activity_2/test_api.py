import pytest
import shutil
import inventory
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    temp_csv = tmp_path / "inventory.csv"

    shutil.copy(inventory.CSV_FILE, temp_csv)

    monkeypatch.setattr(
        inventory, "CSV_FILE", temp_csv
    )

    return TestClient(app)


def sample_product():
    return {
        "product_name": "Laptop",
        "category": "Electronics",
        "unit_price": 45000,
        "quantity": 10,
        "reorder_level": 3
    }


# Test 1 - Get all products
def test_get_all_products(client):
    response = client.get("/products")

    assert response.status_code == 200
    assert len(response.json()) == 3


# Test 2 - Get specific product
def test_get_specific_product(client):
    response = client.get("/products/201")

    assert response.status_code == 200
    assert response.json()["product_name"] == "Keyboard"


# Test 3 - Product not found
def test_product_not_found(client):
    response = client.get("/products/999")

    assert response.status_code == 404


# Test 4 - Filter by category
def test_category_filter(client):
    response = client.get(
        "/products?category=Accessories"
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


# Test 5 - Low stock filter
def test_low_stock_filter(client):
    response = client.get(
        "/products?low_stock=true"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["product_name"] == "Mouse"


# Test 6 - Products with sufficient stock
def test_sufficient_stock_filter(client):
    response = client.get(
        "/products?low_stock=false"
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


# Test 7 - Create product
def test_create_product(client):
    response = client.post(
        "/products", json=sample_product()
    )

    assert response.status_code == 201
    assert response.json()["product_name"] == "Laptop"


# Test 8 - Duplicate product
def test_duplicate_product(client):
    data = sample_product()

    first = client.post("/products", json=data)
    assert first.status_code == 201

    response = client.post("/products", json=data)

    assert response.status_code == 409


# Test 9 - Invalid price
def test_invalid_price(client):
    data = sample_product()
    data["unit_price"] = -100

    response = client.post("/products", json=data)

    assert response.status_code == 422


# Test 10 - Invalid quantity
def test_invalid_quantity(client):
    data = sample_product()
    data["quantity"] = -5

    response = client.post("/products", json=data)

    assert response.status_code == 422


# Test 11 - PUT product
def test_update_product(client):
    data = {
        "product_name": "Keyboard",
        "category": "Accessories",
        "unit_price": 1000,
        "quantity": 15,
        "reorder_level": 5
    }

    response = client.put(
        "/products/201", json=data
    )

    assert response.status_code == 200
    assert response.json()["unit_price"] == 1000


# Test 12 - PATCH product
def test_patch_product(client):
    response = client.patch(
        "/products/201",
        json={"unit_price": 900}
    )

    assert response.status_code == 200
    assert response.json()["unit_price"] == 900


# Test 13 - Sell product
def test_sell_product(client):
    response = client.post(
        "/products/201/sell",
        json={"quantity": 3}
    )

    assert response.status_code == 200
    assert response.json()["sold_quantity"] == 3
    assert response.json()["remaining_quantity"] == 12
    assert response.json()["total_amount"] == 2400


# Test 14 - Insufficient stock
def test_insufficient_stock(client):
    response = client.post(
        "/products/202/sell",
        json={"quantity": 10}
    )

    assert response.status_code == 409

    product = client.get("/products/202")

    assert product.json()["quantity"] == 4


# Test 15 - Restock product
def test_restock_product(client):
    response = client.post(
        "/products/202/restock",
        json={"quantity": 10}
    )

    assert response.status_code == 200
    assert response.json()["new_quantity"] == 14


# Test 16 - Invalid sell quantity
def test_invalid_sell_quantity(client):
    response = client.post(
        "/products/201/sell",
        json={"quantity": 0}
    )

    assert response.status_code == 422


# Test 17 - Invalid restock quantity
def test_invalid_restock_quantity(client):
    response = client.post(
        "/products/201/restock",
        json={"quantity": -5}
    )

    assert response.status_code == 422


# Test 18 - Delete product with existing stock
def test_delete_product_with_stock(client):
    response = client.delete("/products/201")

    assert response.status_code == 409


# Test 19 - Delete product with zero stock
def test_delete_zero_stock_product(client):
    sold = client.post(
        "/products/202/sell",
        json={"quantity": 4}
    )

    assert sold.status_code == 200

    response = client.delete("/products/202")

    assert response.status_code == 204

    response = client.get("/products/202")

    assert response.status_code == 404


# Test 20 - Verify CSV persistence
def test_csv_persistence(client):
    response = client.post(
        "/products", json=sample_product()
    )

    assert response.status_code == 201

    product_id = response.json()["product_id"]

    with open(inventory.CSV_FILE, encoding="utf-8") as file:
        import csv
        records = list(csv.DictReader(file))

    assert any(
        record["product_id"] == product_id
        for record in records
    )