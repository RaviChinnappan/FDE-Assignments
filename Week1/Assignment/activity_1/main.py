
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal

import enrollments

app = FastAPI(title="Course Enrollment Management")

enrollments.initialize_csv()


# 1. POST request model
class EnrollmentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    student_name: str
    email: EmailStr
    course: Literal["Python", "Playwright", "FastAPI"]
    fee_paid: int = Field(ge=0, strict=True)


# 2. PUT request model
class EnrollmentUpdate(EnrollmentCreate):
    status: Literal["Active", "Completed", "Cancelled"]


# 3. PATCH request model
class EnrollmentPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    student_name: str | None = None
    email: EmailStr | None = None
    course: Literal["Python", "Playwright", "FastAPI"] | None = None
    fee_paid: int | None = Field(default=None, ge=0, strict=True)
    status: Literal["Active", "Completed", "Cancelled"] | None = None


# 4. GET all enrollments
@app.get("/enrollments")
def get_all_enrollments(
    course: str | None = None,
    status: str | None = None,
    search: str | None = None
):
    return enrollments.list_enrollments(course, status, search)


# 5. GET specific enrollment
@app.get("/enrollments/{enrollment_id}")
def get_enrollment(enrollment_id: str):
    return enrollments.get_enrollment(enrollment_id)


# 6. POST - Create enrollment
@app.post("/enrollments", status_code=201)
def create_enrollment(enrollment: EnrollmentCreate):
    data = enrollment.model_dump()

    return enrollments.create_enrollment(data)


# 7. PUT - Replace enrollment
@app.put("/enrollments/{enrollment_id}")
def update_enrollment(
    enrollment_id: str,
    enrollment: EnrollmentUpdate
):
    data = enrollment.model_dump()

    return enrollments.replace_enrollment(enrollment_id, data)


# 8. PATCH - Update selected fields
@app.patch("/enrollments/{enrollment_id}")
def patch_enrollment(
    enrollment_id: str,
    enrollment: EnrollmentPatch
):
    changes = enrollment.model_dump(exclude_unset=True)

    # Reject explicitly supplied null values
    for field, value in changes.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    return enrollments.patch_enrollment(enrollment_id, changes)


# 9. DELETE - Remove enrollment
@app.delete("/enrollments/{enrollment_id}", status_code=204)
def delete_enrollment(enrollment_id: str):
    enrollments.delete_enrollment(enrollment_id)

    return Response(status_code=204)
