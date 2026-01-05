from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import NoResultFound

from app.schemas.product import ProductCreateSchema, ProductResponseSchema, ProductUpdateSchema
from app.services.product import ProductService
from app.dependencies import get_db as get_async_db

router = APIRouter(prefix="/product", tags=["product"])


@router.get("/", response_model=list[ProductResponseSchema])
async def list_products(
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    return await service.list()


@router.get("/{product_id}", response_model=ProductResponseSchema)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    obj = await service.get(product_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Product not found")
    return obj


@router.post("/", response_model=ProductResponseSchema, status_code=201)
async def create_product(
    product: ProductCreateSchema,
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    return await service.create(product)


@router.patch("/{product_id}", response_model=ProductResponseSchema)
async def partial_update_product(
    product_id: str,
    product: ProductUpdateSchema,
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    try:
        return await service.partial_update(product_id, product)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="Product not found")


@router.put("/{product_id}", response_model=ProductResponseSchema)
async def update_product(
    product_id: str,
    product: ProductCreateSchema,
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    try:
        return await service.update(product_id, product)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="Product not found")


@router.delete("/{product_id}", response_model=ProductResponseSchema)
async def delete_product(
    product_id: str,
    db: AsyncSession = Depends(get_async_db),
):
    service = ProductService(db)
    try:
        return await service.delete(product_id)
    except NoResultFound:
        raise HTTPException(status_code=404, detail="Product not found")
