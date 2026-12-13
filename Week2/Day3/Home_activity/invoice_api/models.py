from pydantic import BaseModel, Field
from typing import Optional


class Invoice(BaseModel):
    id: int
    vendor: Optional[str] = None
    amount: float = Field(gt=0)
    status: str = "PENDING"