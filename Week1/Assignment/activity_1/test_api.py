from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


# Test 1 - Get all enrollments
def test_get_all_enrollments():
    response = client.get("/enrollments")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test 2 - Get specific enrollment
def test_get_specific_enrollment():
    response = client.get("/enrollments/101")

    assert response.status_code == 200
    assert response.json()["enrollment_id"] == "101"


# Test 3 - Unknown enrollment
def test_enrollment_not_found():
    response = client.get("/enrollments/unknown")

    assert response.status_code == 404


# Test 4 - Filter by course
def test_filter_by_course():
    response = client.get("/enrollments?course=Python")

    assert response.status_code == 200
    assert len(response.json()) > 0

    for enrollment in response.json():
        assert enrollment["course"] == "Python"


# Test 5 - Multiple filters
def test_multiple_filters():
    response = client.get(
        "/enrollments?course=Python&status=Active"
    )

    assert response.status_code == 200
    assert len(response.json()) > 0

    for enrollment in response.json():
        assert enrollment["course"] == "Python"
        assert enrollment["status"] == "Active"


import pytest
import enrollments
import shutil


# Use a temporary CSV for testing
@pytest.fixture
def test_client(tmp_path, monkeypatch):
    temp_csv = tmp_path / "enrollments.csv"

    shutil.copy(enrollments.CSV_FILE, temp_csv)

    monkeypatch.setattr(
        enrollments, "CSV_FILE", temp_csv
    )

    return TestClient(app)


def sample_enrollment():
    return {
        "student_name": "Kiran",
        "email": "kiran@example.com",
        "course": "FastAPI",
        "fee_paid": 5000
    }


# Test 6 - Create enrollment
def test_create_enrollment(test_client):
    response = test_client.post(
        "/enrollments",
        json=sample_enrollment()
    )

    assert response.status_code == 201
    assert response.json()["status"] == "Active"


# Test 7 - Duplicate email
def test_duplicate_email(test_client):
    data = sample_enrollment()
    data["email"] = "arun@example.com"

    response = test_client.post(
        "/enrollments", json=data
    )

    assert response.status_code == 409


# Test 8 - Excess course fee
def test_invalid_fee(test_client):
    data = sample_enrollment()
    data["fee_paid"] = 20000

    response = test_client.post(
        "/enrollments", json=data
    )

    assert response.status_code == 422


# Test 9 - Invalid course
def test_invalid_course(test_client):
    data = sample_enrollment()
    data["course"] = "Java"

    response = test_client.post(
        "/enrollments", json=data
    )

    assert response.status_code == 422


# Test 10 - PUT enrollment
def test_update_enrollment(test_client):
    data = {
        "student_name": "Arun Kumar",
        "email": "arun@example.com",
        "course": "Python",
        "fee_paid": 12000,
        "status": "Completed"
    }

    response = test_client.put(
        "/enrollments/101", json=data
    )

    assert response.status_code == 200
    assert response.json()["student_name"] == "Arun Kumar"


# Test 11 - PATCH enrollment
def test_patch_enrollment(test_client):
    response = test_client.patch(
        "/enrollments/101",
        json={"status": "Completed"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Completed"


# Test 12 - Completion without full fee
def test_incomplete_payment(test_client):
    created = test_client.post(
        "/enrollments",
        json=sample_enrollment()
    )

    assert created.status_code == 201

    enrollment_id = created.json()["enrollment_id"]

    response = test_client.patch(
        f"/enrollments/{enrollment_id}",
        json={"status": "Completed"}
    )

    assert response.status_code == 422


# Test 13 - Cancelled enrollment restriction
def test_cancelled_enrollment(test_client):
    response = test_client.patch(
        "/enrollments/101",
        json={"status": "Cancelled"}
    )

    assert response.status_code == 200

    response = test_client.patch(
        "/enrollments/101",
        json={"status": "Active"}
    )

    assert response.status_code == 422


# Test 14 - Delete enrollment
def test_delete_enrollment(test_client):
    response = test_client.delete(
        "/enrollments/101"
    )

    assert response.status_code == 204

    response = test_client.get(
        "/enrollments/101"
    )

    assert response.status_code == 404


# Test 15 - Verify CSV persistence
def test_csv_persistence(test_client):
    response = test_client.post(
        "/enrollments",
        json=sample_enrollment()
    )

    assert response.status_code == 201

    enrollment_id = response.json()["enrollment_id"]

    records = enrollments.read_enrollments()

    assert any(
        record["enrollment_id"] == enrollment_id
        for record in records
    )