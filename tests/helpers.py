from datetime import datetime, timezone
from uuid import uuid4
from app.models.product import Product
from app.models.order import Order
from app.utils.enums import OrderStatus
from sqlalchemy.ext.asyncio import AsyncSession


async def create_test_product(
    session: AsyncSession, name="Test Product", price=100, stock_quantity=10
):
    product = Product(
        id=uuid4(),
        name=name,
        price=price,
        stock_quantity=stock_quantity,
        created_at=datetime.now(timezone.utc),
    )
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


async def create_test_order(
    session: AsyncSession, status=OrderStatus.PENDING.value
):
    order = Order(
        id=uuid4(),
        status=status,
        created_at=datetime.now(timezone.utc),
    )
    session.add(order)
    await session.commit()
    await session.refresh(order)
    return order
