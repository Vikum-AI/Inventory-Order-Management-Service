from sqlalchemy import Column, Enum
from app.models.base import BaseModel, SoftDeleteMixin
from sqlalchemy.orm import relationship

from app.utils.enums import OrderStatus


class Order(BaseModel, SoftDeleteMixin):
    status = Column(Enum(OrderStatus),
                    default=OrderStatus.PENDING, nullable=False)

    order_items = relationship(
        "OrderItem",
        back_populates="order",
        lazy="selectin",
        cascade="all, delete-orphan"
    )
