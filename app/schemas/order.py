from typing import List
from uuid import UUID
from pydantic import BaseModel
from app.schemas.base import BaseSchema
from app.schemas.order_item import OrderItemSchema


class OrderItemRequestSchema(BaseModel):
    product_id: UUID
    quantity_ordered: int


class OrderCreateSchema(BaseModel):
    orders: List[OrderItemRequestSchema]


class OrderResponseSchema(BaseSchema):
    status: str
    order_items: List[OrderItemSchema] = []
