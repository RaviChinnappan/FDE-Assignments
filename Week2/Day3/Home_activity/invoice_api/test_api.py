import pytest
from fastapi.testclient import TestClient
from main import app
from repository import load_invoices, save_invoices

client = TestClient(app)


# Preserve original data and restore after testing
@pytest.fixture(autouse=True)
def restore_data():
    original_data = load_invoices()
    yield
    save_invoices(original_data)


# Test 1: Get all invoices and verify approvals
def test_get_all_invoices():
    response = client.get("/invoices")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 10

    expected = {
        1: "STANDARD",
        2: "STANDARD",
        3: "MANAGER_REVIEW",
        4: "MANAGER_REVIEW",
        5: "MANAGER_REVIEW",
        6: "FINANCE_REVIEW",
        7: "INVALID",
        8: "FINANCE_REVIEW",
        9: "STANDARD",
        10: "MANAGER_REVIEW"
    }

    for invoice in data:
        assert invoice["approval"] == expected[invoice["id"]]


# Test 2: Get existing invoice
def test_get_existing_invoice():
    response = client.get("/invoices/3")

    assert response.status_code == 200
    assert response.json()["id"] == 3
    assert response.json()["approval"] == "MANAGER_REVIEW"


# Test 3: Get missing invoice
def test_get_missing_invoice():
    response = client.get("/invoices/999")

    assert response.status_code == 404


# Test 4: Create valid invoice
def test_create_invoice():
    response = client.post("/invoices", json={
        "id": 11,
        "vendor": "Test Co",
        "amount": 30000
    })

    assert response.status_code == 200
    assert response.json()["id"] == 11

    response = client.get("/invoices/11")
    assert response.status_code == 200
    assert response.json()["approval"] == "MANAGER_REVIEW"


# Test 5: Invalid amount
def test_invalid_amount():
    response = client.post("/invoices", json={
        "id": 12,
        "vendor": "Bad Co",
        "amount": "abc"
    })

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "amount"


# Test 6: Negative amount
def test_negative_amount():
    response = client.post("/invoices", json={
        "id": 13,
        "vendor": "Neg Co",
        "amount": -5
    })

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "greater_than"


# Test 7: Delete existing invoice
def test_delete_invoice():
    client.post("/invoices", json={
        "id": 11,
        "vendor": "Test Co",
        "amount": 30000
    })

    response = client.delete("/invoices/11")
    assert response.status_code == 200

    response = client.get("/invoices/11")
    assert response.status_code == 404


# Test 8: Delete missing invoice
def test_delete_missing_invoice():
    response = client.delete("/invoices/999")

    assert response.status_code == 404


# Test 9: Verify data persistence
def test_data_persistence():
    response = client.post("/invoices", json={
        "id": 11,
        "vendor": "Test Co",
        "amount": 30000
    })

    assert response.status_code == 200

    saved_data = load_invoices()
    assert any(row["id"] == 11 for row in saved_data)

    response = client.delete("/invoices/11")
    assert response.status_code == 200

    saved_data = load_invoices()
    assert not any(row["id"] == 11 for row in saved_data)