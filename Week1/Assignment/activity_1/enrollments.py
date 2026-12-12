
import csv
from pathlib import Path
from uuid import uuid4
from fastapi import HTTPException


CSV_FILE = Path(__file__).resolve().with_name("enrollments.csv")

HEADERS = [
    "enrollment_id",
    "student_name",
    "email",
    "course",
    "fee_paid",
    "status"
]

COURSE_FEES = {
    "Python": 12000,
    "Playwright": 15000,
    "FastAPI": 10000
}

VALID_STATUSES = ["Active", "Completed", "Cancelled"]


# 1. Initialize CSV file
def initialize_csv():
    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=HEADERS)
            writer.writeheader()


# 2. Read all enrollments
def read_enrollments():
    with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        enrollments = list(reader)

    for enrollment in enrollments:
        enrollment["fee_paid"] = int(enrollment["fee_paid"])

    return enrollments


# 3. Save enrollments to CSV
def save_enrollments(enrollments):
    temp_file = CSV_FILE.with_suffix(".tmp")

    with temp_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(enrollments)

    temp_file.replace(CSV_FILE)


# 4. Find a specific enrollment
def find_enrollment(enrollments, enrollment_id):
    for enrollment in enrollments:
        if enrollment["enrollment_id"] == enrollment_id:
            return enrollment

    raise HTTPException(
        status_code=404,
        detail="Enrollment not found"
    )


# 5. Validate business rules
def validate_enrollment(data, enrollments, current=None):

    # Validate student name
    if not data["student_name"].strip():
        raise HTTPException(
            status_code=422,
            detail="Student name cannot be empty"
        )

    # Validate course
    if data["course"] not in COURSE_FEES:
        raise HTTPException(
            status_code=422,
            detail="Invalid course"
        )

    # Validate fee
    total_fee = COURSE_FEES[data["course"]]

    if data["fee_paid"] < 0 or data["fee_paid"] > total_fee:
        raise HTTPException(
            status_code=422,
            detail=f"Fee must be between 0 and {total_fee}"
        )

    # Validate status
    if data["status"] not in VALID_STATUSES:
        raise HTTPException(
            status_code=422,
            detail="Invalid enrollment status"
        )

    # Completed requires full payment
    if data["status"] == "Completed":
        if data["fee_paid"] != total_fee:
            raise HTTPException(
                status_code=422,
                detail="Full course fee must be paid before completion"
            )

    # Cancelled enrollment cannot be reactivated
    if current is not None:
        if current["status"] == "Cancelled":
            if data["status"] != "Cancelled":
                raise HTTPException(
                    status_code=422,
                    detail="Cancelled enrollment cannot be reactivated"
                )

    # Check duplicate email
    for enrollment in enrollments:

        # Ignore the current record during update
        if current is not None:
            if enrollment["enrollment_id"] == current["enrollment_id"]:
                continue

        if enrollment["email"].lower() == data["email"].lower():
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )


# 6. GET all enrollments with filters
def list_enrollments(course=None, status=None, search=None):
    enrollments = read_enrollments()
    result = []

    for enrollment in enrollments:

        if course is not None:
            if enrollment["course"].lower() != course.lower():
                continue

        if status is not None:
            if enrollment["status"].lower() != status.lower():
                continue

        if search is not None:
            if search.lower() not in enrollment["student_name"].lower():
                continue

        result.append(enrollment)

    return result


# 7. GET a specific enrollment
def get_enrollment(enrollment_id):
    enrollments = read_enrollments()

    return find_enrollment(enrollments, enrollment_id)


# 8. POST - Create enrollment
def create_enrollment(data):
    enrollments = read_enrollments()

    new_enrollment = data.copy()

    new_enrollment["enrollment_id"] = str(uuid4())
    new_enrollment["status"] = "Active"

    validate_enrollment(new_enrollment, enrollments)

    enrollments.append(new_enrollment)

    save_enrollments(enrollments)

    return new_enrollment


# 9. PUT - Replace enrollment
def replace_enrollment(enrollment_id, data):
    enrollments = read_enrollments()

    current = find_enrollment(enrollments, enrollment_id)

    updated = data.copy()
    updated["enrollment_id"] = enrollment_id

    validate_enrollment(updated, enrollments, current)

    current.update(updated)

    save_enrollments(enrollments)

    return current


# 10. PATCH - Update selected fields
def patch_enrollment(enrollment_id, changes):
    enrollments = read_enrollments()

    current = find_enrollment(enrollments, enrollment_id)

    updated = current.copy()

    updated.update(changes)

    validate_enrollment(updated, enrollments, current)

    current.update(updated)

    save_enrollments(enrollments)

    return current


# 11. DELETE - Remove enrollment
def delete_enrollment(enrollment_id):
    enrollments = read_enrollments()

    current = find_enrollment(enrollments, enrollment_id)

    enrollments.remove(current)

    save_enrollments(enrollments)
