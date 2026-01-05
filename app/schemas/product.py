
from pydantic import BaseModel
from typing import Optional
from app.schemas.base import BaseSchema


class ProductCreateSchema(BaseModel):
    name: str
    price: int
    stock_quantity: int


class ProductUpdateSchema(BaseModel):
    name: Optional[str] = None
    price: Optional[int] = None
    stock_quantity: Optional[int] = None


class ProductResponseSchema(BaseSchema):
    name: str
    price: int
    stock_quantity: int
