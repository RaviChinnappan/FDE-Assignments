import pytest
from fastapi.testclient import TestClient
from main import app
from repository import load_expenses, delete_expense

client = TestClient(app)


# Clean up PostgreSQL test data after each test
@pytest.fixture(autouse=True)
def restore_data():
    original_data = load_expenses()

    if any(expense["id"] == 9999 for expense in original_data):
        pytest.fail("Test ID 9999 already exists in database")

    yield

    delete_expense(9999)


# Sample expense for testing
test_expense = {
    "id": 9999,
    "employee": "Test Employee",
    "category": "TRAVEL",
    "amount": 15000,
    "status": "PENDING"
}


# 1. GET all expenses
def test_get_all_expenses():
    response = client.get("/expenses")

    assert response.status_code == 200
    assert len(response.json()) == 13


# 2. GET existing expense
def test_get_existing_expense():
    response = client.get("/expenses/3")

    assert response.status_code == 200
    assert response.json()["id"] == 3
    assert response.json()["approval"] == "MANAGER_REVIEW"


# 3. GET nonexistent expense
def test_get_missing_expense():
    response = client.get("/expenses/99999")

    assert response.status_code == 404


# 4. GET approval filter
def test_approval_filter():
    response = client.get(
        "/expenses?approval=FINANCE_REVIEW"
    )

    assert response.status_code == 200
    assert len(response.json()) == 2

    for expense in response.json():
        assert expense["approval"] == "FINANCE_REVIEW"


# 5. GET expense summary
def test_expense_summary():
    response = client.get("/expenses/summary")

    assert response.status_code == 200

    summary = response.json()

    assert summary["total_claims"] == 13
    assert summary["total_amount"] == pytest.approx(240550.48)
    assert summary["by_approval"]["AUTO_APPROVE"] == 5
    assert summary["by_approval"]["MANAGER_REVIEW"] == 5
    assert summary["by_approval"]["FINANCE_REVIEW"] == 2
    assert summary["by_approval"]["INVALID"] == 1


# 6. POST new expense
def test_create_expense():
    response = client.post(
        "/expenses", json=test_expense
    )

    assert response.status_code == 200
    assert response.json()["id"] == 9999
    assert response.json()["approval"] == "MANAGER_REVIEW"


# 7. POST duplicate expense
def test_duplicate_expense():
    client.post("/expenses", json=test_expense)

    response = client.post(
        "/expenses", json=test_expense
    )

    assert response.status_code == 400


# 8. POST invalid amount
def test_invalid_amount():
    expense = test_expense.copy()
    expense["amount"] = "abc"

    response = client.post("/expenses", json=expense)

    assert response.status_code == 422


# 9. POST negative amount
def test_negative_amount():
    expense = test_expense.copy()
    expense["amount"] = -250

    response = client.post("/expenses", json=expense)

    assert response.status_code == 422


# 10. POST missing employee
def test_missing_employee():
    expense = test_expense.copy()
    expense.pop("employee")

    response = client.post("/expenses", json=expense)

    assert response.status_code == 200
    assert response.json()["approval"] == "INVALID"


# 11. DELETE existing expense
def test_delete_expense():
    client.post("/expenses", json=test_expense)

    response = client.delete("/expenses/9999")

    assert response.status_code == 200

    response = client.get("/expenses/9999")

    assert response.status_code == 404


# 12. DELETE nonexistent expense
def test_delete_missing_expense():
    response = client.delete("/expenses/99999")

    assert response.status_code == 404


# 13. 13. Verify PostgreSQL persistence
def test_data_persistence():
    response = client.post(
        "/expenses", json=test_expense
    )

    assert response.status_code == 200

    expenses = load_expenses()

    assert any(
        expense["id"] == 9999
        for expense in expenses
    )

    response = client.delete("/expenses/9999")

    assert response.status_code == 200

    expenses = load_expenses()

    assert not any(
        expense["id"] == 9999
        for expense in expenses
    )