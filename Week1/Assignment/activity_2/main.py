
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal

import inventory


app = FastAPI(title="Inventory and Stock Management")

inventory.initialize_csv()


# 1. POST and PUT request model
class Product(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_name: str
    category: str
    unit_price: Decimal = Field(gt=0, decimal_places=2)
    quantity: int = Field(ge=0, strict=True)
    reorder_level: int = Field(ge=0, strict=True)


# 2. PATCH request model
class ProductPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_name: str | None = None
    category: str | None = None

    unit_price: Decimal | None = Field(
        default=None, gt=0, decimal_places=2
    )

    quantity: int | None = Field(
        default=None, ge=0, strict=True
    )

    reorder_level: int | None = Field(
        default=None, ge=0, strict=True
    )


# 3. SELL and RESTOCK request model
class StockRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quantity: int = Field(gt=0, strict=True)


# 4. GET all products
@app.get("/products")
def get_all_products(
    category: str | None = None,
    low_stock: bool | None = None
):
    return inventory.list_products(category, low_stock)


# 5. GET specific product
@app.get("/products/{product_id}")
def get_product(product_id: str):
    return inventory.get_product(product_id)


# 6. POST - Create product
@app.post("/products", status_code=201)
def create_product(product: Product):
    data = product.model_dump()

    return inventory.create_product(data)


# 7. PUT - Replace product
@app.put("/products/{product_id}")
def update_product(product_id: str, product: Product):
    data = product.model_dump()

    return inventory.replace_product(product_id, data)


# 8. PATCH - Update selected fields
@app.patch("/products/{product_id}")
def patch_product(product_id: str, product: ProductPatch):
    changes = product.model_dump(exclude_unset=True)

    for field, value in changes.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )

    return inventory.patch_product(product_id, changes)


# 9. DELETE - Remove product
@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: str):
    inventory.delete_product(product_id)

    return Response(status_code=204)


# 10. SELL product
@app.post("/products/{product_id}/sell")
def sell_product(product_id: str, stock: StockRequest):
    return inventory.sell_product(
        product_id,
        stock.quantity
    )


# 11. RESTOCK product
@app.post("/products/{product_id}/restock")
def restock_product(product_id: str, stock: StockRequest):
    return inventory.restock_product(
        product_id,
        stock.quantity
    )
