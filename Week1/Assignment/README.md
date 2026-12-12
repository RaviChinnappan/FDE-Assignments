# FDE - Week 1 Assignment

## Project Overview

This assignment demonstrates the development of REST APIs using Python, FastAPI, Pydantic and CSV-based persistent storage.

## Activity 1 - Course Enrollment Management

Features:

- Create, retrieve, update and delete enrollments.
- Filter enrollments by course and status.
- Search by student name.
- Generate unique enrollment IDs.
- Validate course fees and enrollment status.
- Prevent duplicate email addresses.
- Persist enrollment records in CSV.

## Activity 2 - Inventory Management

Features:

- Create, retrieve, update and delete products.
- Filter products by category and stock availability.
- Sell and restock products.
- Validate product prices and quantities.
- Prevent sales exceeding available stock.
- Prevent deletion of products with existing stock.
- Persist inventory records in CSV.

## Technologies Used

- Python
- FastAPI
- Pydantic
- Uvicorn
- CSV
- Pytest
- FastAPI TestClient
- Swagger UI

## Installation

From the Assignment directory:

```bash
python -m pip install -r requirements.txt
```

## Run Activity 1

```bash
cd activity_1
python -m uvicorn main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## Run Activity 2

Stop the Activity 1 server before starting Activity 2.

From the Assignment directory:

```bash
cd activity_2
python -m uvicorn main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## Automated Testing

Navigate to each activity directory separately and execute:

```bash
python -m pytest test_api.py -v
```

## Test Results

| Activity | Passed | Failed |
|---|---:|---:|
| Activity 1 | 15 | 0 |
| Activity 2 | 20 | 0 |
| Total | 35 | 0 |

All implemented automated tests passed.

Detailed test results are available in TEST_RESULTS.md.

## Key Learnings

- REST API development using FastAPI.
- GET, POST, PUT, PATCH and DELETE operations.
- Request validation using Pydantic.
- CSV file reading and writing.
- Separation of API routes and business logic.
- HTTP status codes and exception handling.
- Automated API testing using pytest.
- Business rule validation and persistent storage.