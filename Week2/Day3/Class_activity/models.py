from pydantic import BaseModel, Field


class Address(BaseModel):
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(pattern=r"^[A-Z]{2}$")
    zip: str = Field(pattern=r"^\d{5}(-\d{4})?$")


class Invoice(BaseModel):
    invoice_id: str = Field(pattern=r"^INV-\d+$")
    vendor_name: str = Field(min_length=1)
    amount: float = Field(gt=0)
    status: str
    address: Address
