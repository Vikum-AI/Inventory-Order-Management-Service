from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.product import Product
from app.services.base import BaseService
from app.schemas.order import OrderCreateSchema
from app.utils.enums import OrderStatus


class OrderService(BaseService):
    model = Order

    async def create(self, obj_in: OrderCreateSchema):
        try:
            order_items = []

            items = sorted(obj_in.orders, key=lambda x: x.product_id)
            product_ids = [item.product_id for item in items]

            stmt = (
                select(Product)
                .where(Product.id.in_(product_ids))
                .with_for_update()
            )
            result = await self.db_session.execute(stmt)
            products = result.scalars().all()

            product_map = {p.id: p for p in products}

            if len(product_map) != len(product_ids):
                raise ValueError(f"Unexpected error occurred")

            for item in items:
                product = product_map[item.product_id]

                if product.stock_quantity < item.quantity_ordered:
                    raise ValueError(
                        f"Insufficient stock for product {product.id}"
                    )

                product.stock_quantity -= item.quantity_ordered

                order_items.append(
                    OrderItem(
                        product_id=product.id,
                        quantity_ordered=item.quantity_ordered,
                        price_at_order=product.price,
                    )
                )

            order = Order(
                status=OrderStatus.PENDING.value,
                created_at=datetime.now(timezone.utc),
            )

            self.db_session.add(order)
            await self.db_session.flush()

            for order_item in order_items:
                order_item.order_id = order.id

            self.db_session.add_all(order_items)
            await self.db_session.commit()

            await self.db_session.refresh(order)
            return order

        except IntegrityError as e:
            await self.db_session.rollback()
            raise ValueError(
                "Order creation failed due to a database constraint") from e

        except (ValueError, KeyError):
            await self.db_session.rollback()
            raise

    async def get(self, id):
        stmt = (
            select(self.model)
            .options(selectinload(self.model.order_items))
            .where(
                self.model.id == id,
                self.model.deleted_at.is_(None),
            )
        )

        result = await self.db_session.execute(stmt)
        obj = result.scalars().first()
        return obj

    async def list(self):
        stmt = (
            select(self.model)
            .options(selectinload(self.model.order_items))
            .where(self.model.deleted_at.is_(None))
            .order_by(self.model.created_at.desc())
        )

        result = await self.db_session.execute(stmt)
        orders = result.scalars().all()
        return orders
