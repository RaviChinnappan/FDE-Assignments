from pydantic import BaseModel, Field

class AmazonProductListing(BaseModel):
    product_id: int
    amount: int = Field(gt=0)
    quantity: int = Field(ge=0)
    review_count: int | None = Field(default=None, ge=1, le=5)
    description: str
    




#create product outside class   
product = AmazonProductListing(
    product_id=123,
    amount=999,
    quantity=10,
    review_count=4,
    description="Wireless Keyboard"
)

print(product)