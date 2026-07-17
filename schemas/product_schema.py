from pydantic import BaseModel, Field


class ProductSchema(BaseModel):
    product_id: int
    sku: str
    product_name: str
    brand: str
    category: str
    supplier: str
    cost_price: float
    selling_price: float
    discount_percent: int
    stock_quantity: int
    warehouse: str
    weight_kg: float
    color: str
    warranty_months: int
    rating: float = Field(ge=0, le=5)
    review_count: int
    created_at: str
    updated_at: str
