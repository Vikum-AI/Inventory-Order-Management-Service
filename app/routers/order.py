from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.order import OrderCreateSchema, OrderResponseSchema
from app.services.order import OrderService
from app.dependencies import get_db as get_async_db

router = APIRouter(prefix="/order", tags=["order"])


@router.get("/", response_model=list[OrderResponseSchema])
async def list_orders(
    db: AsyncSession = Depends(get_async_db),
):
    service = OrderService(db)
    return await service.list()


@router.get("/{order_id}", response_model=OrderResponseSchema)
async def get_order(
    order_id: str,
    db: AsyncSession = Depends(get_async_db),
):
    service = OrderService(db)
    obj = await service.get(order_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Order not found")
    return obj


@router.post("/", response_model=OrderResponseSchema, status_code=201)
async def create_order(
    order: OrderCreateSchema,
    db: AsyncSession = Depends(get_async_db),
):
    try:
        service = OrderService(db)
        return await service.create(order)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
