from app.services.base import BaseService
from app.models.product import Product


class ProductService(BaseService):
    model = Product
