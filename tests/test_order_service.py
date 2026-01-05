import pytest
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from app.services.order import OrderService
from app.schemas.order import OrderCreateSchema, OrderItemRequestSchema
from app.models.order import Order
from app.models.product import Product
from app.utils.enums import OrderStatus
from tests.helpers import create_test_product, create_test_order


@pytest.mark.asyncio
async def test_create_order_success(db_session):
    product1 = await create_test_product(db_session, stock_quantity=5)
    product2 = await create_test_product(db_session, stock_quantity=10)

    order_data = OrderCreateSchema(
        orders=[
            OrderItemRequestSchema(product_id=product1.id, quantity_ordered=3),
            OrderItemRequestSchema(product_id=product2.id, quantity_ordered=7),
        ]
    )

    service = OrderService(db_session)
    order = await service.create(order_data)

    assert order.id is not None
    assert order.status == OrderStatus.PENDING.value
    assert len(order.order_items) == 2

    refreshed_p1 = await db_session.get(type(product1), product1.id)
    refreshed_p2 = await db_session.get(type(product2), product2.id)
    assert refreshed_p1.stock_quantity == 2
    assert refreshed_p2.stock_quantity == 3


@pytest.mark.asyncio
async def test_create_order_single_item(db_session):
    product = await create_test_product(db_session, stock_quantity=10)

    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(
            product_id=product.id, quantity_ordered=5)]
    )

    service = OrderService(db_session)
    order = await service.create(order_data)

    assert order.id is not None
    assert order.status == OrderStatus.PENDING.value
    assert len(order.order_items) == 1
    assert order.order_items[0].quantity_ordered == 5

    refreshed_product = await db_session.get(Product, product.id)
    assert refreshed_product.stock_quantity == 5


@pytest.mark.asyncio
async def test_create_order_exact_stock_quantity(db_session):
    product = await create_test_product(db_session, stock_quantity=5)

    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(
            product_id=product.id, quantity_ordered=5)]
    )

    service = OrderService(db_session)
    order = await service.create(order_data)

    assert order.id is not None
    refreshed_product = await db_session.get(Product, product.id)
    assert refreshed_product.stock_quantity == 0


@pytest.mark.asyncio
async def test_create_order_insufficient_stock(db_session):
    product = await create_test_product(db_session, stock_quantity=2)

    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(
            product_id=product.id, quantity_ordered=5)]
    )

    service = OrderService(db_session)
    with pytest.raises(ValueError) as exc_info:
        await service.create(order_data)
    assert "Insufficient stock" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_order_product_not_found(db_session):
    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(product_id=uuid4(), quantity_ordered=1)]
    )
    service = OrderService(db_session)
    with pytest.raises(ValueError) as exc_info:
        await service.create(order_data)
    assert "Unexpected error occurred" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_order_partial_products_not_found(db_session):
    product = await create_test_product(db_session, stock_quantity=10)

    order_data = OrderCreateSchema(
        orders=[
            OrderItemRequestSchema(product_id=product.id, quantity_ordered=1),
            OrderItemRequestSchema(product_id=uuid4(), quantity_ordered=1),
        ]
    )

    service = OrderService(db_session)
    with pytest.raises(ValueError) as exc_info:
        await service.create(order_data)
    assert "Unexpected error occurred" in str(exc_info.value)


@pytest.mark.asyncio
async def test_create_order_stock_rollback_on_failure(db_session):
    product1 = await create_test_product(db_session, stock_quantity=10)
    product2 = await create_test_product(db_session, stock_quantity=2)
    p1_id, p2_id = product1.id, product2.id

    order_data = OrderCreateSchema(
        orders=[
            OrderItemRequestSchema(product_id=p1_id, quantity_ordered=5),
            OrderItemRequestSchema(product_id=p2_id, quantity_ordered=10),
        ]
    )

    service = OrderService(db_session)
    with pytest.raises(ValueError):
        await service.create(order_data)

    db_session.expire_all()
    refreshed_p1 = await db_session.get(Product, p1_id)
    refreshed_p2 = await db_session.get(Product, p2_id)
    assert refreshed_p1.stock_quantity == 10
    assert refreshed_p2.stock_quantity == 2


@pytest.mark.asyncio
async def test_create_order_price_at_order_captured(db_session):
    product = await create_test_product(db_session, price=2500, stock_quantity=10)

    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(
            product_id=product.id, quantity_ordered=2)]
    )

    service = OrderService(db_session)
    order = await service.create(order_data)

    assert order.order_items[0].price_at_order == 2500


@pytest.mark.asyncio
async def test_create_order_with_zero_stock(db_session):
    product = await create_test_product(db_session, stock_quantity=0)

    order_data = OrderCreateSchema(
        orders=[OrderItemRequestSchema(
            product_id=product.id, quantity_ordered=1)]
    )

    service = OrderService(db_session)
    with pytest.raises(ValueError) as exc_info:
        await service.create(order_data)
    assert "Insufficient stock" in str(exc_info.value)
