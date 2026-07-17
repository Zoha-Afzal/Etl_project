from pydantic import BaseModel


class OrderProductSchema(BaseModel):
    id: int
    title: str
    price: float
    quantity: int
    total: float
    discountPercentage: float
    discountedTotal: float


class OrderSchema(BaseModel):
    id: int
    products: list[OrderProductSchema]
    total: float
    discountedTotal: float
    userId: int
    totalProducts: int
    totalQuantity: int
