from uuid import UUID
from app.schemas.base import BaseSchema


class OrderItemSchema(BaseSchema):
    order_id: UUID
    product_id: UUID
    quantity_ordered: int
    price_at_order: int
