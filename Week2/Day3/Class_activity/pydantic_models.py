from pydantic import BaseModel, Field

class AmazonProductListing(BaseModel):
    product_id: int
    amount: int
    quantity: int
    review_count: int | None = Field(default=None, ge=1, le=5)
    description: str

    class Config:
        json_schema_extra = {
            "example": {
                "product_id": 123,
                "amount": 999,
                "quantity": 10,
                "review_count": 4,
                "description": "Sample product description"
            }
        }


# Create the product outside the class
product = AmazonProductListing(
    product_id=123,
    amount=999,
    quantity=10,
    review_count=4,
    description="Wireless Keyboard"
)

print(product)