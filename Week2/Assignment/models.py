from pydantic import BaseModel, Field
from typing import Optional


class Expense(BaseModel):
    id: int
    employee: Optional[str] = None
    category: str
    amount: float = Field(gt=0)
    status: str = "PENDING"