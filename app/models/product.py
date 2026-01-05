from sqlalchemy import Column, Integer, String, CheckConstraint
from app.models.base import BaseModel, SoftDeleteMixin


class Product(BaseModel, SoftDeleteMixin):
    name = Column(String, index=True, nullable=False)
    price = Column(Integer, nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)

    __table_args__ = (
        CheckConstraint(stock_quantity >= 0,
                        name='check_stock_quantity_non_negative'), {}
    )
