from sqlalchemy import Column, Integer, ForeignKey
from app.models.base import BaseModel, SoftDeleteMixin

from app.models.order import Order
from app.models.product import Product
from sqlalchemy.orm import relationship


class OrderItem(BaseModel, SoftDeleteMixin):
    order_id = Column(ForeignKey(Order.id), nullable=False)
    product_id = Column(ForeignKey(Product.id), nullable=False)
    quantity_ordered = Column(Integer, nullable=False, default=1)
    price_at_order = Column(Integer, nullable=False)

    order = relationship(
        "Order",
        back_populates="order_items"
    )
