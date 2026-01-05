from app.services.base import BaseService
from app.models.order_item import OrderItem


class OrderItemService(BaseService):
    model = OrderItem
