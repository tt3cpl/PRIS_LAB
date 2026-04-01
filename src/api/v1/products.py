import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import async_session_maker
from src.schemas.product import Product, ProductCreate, ProductUpdate
from src.services.product_service import (
    get_product,
    get_products,
    create_product,
    update_product,
    delete_product,
)
from src.dependencies import get_current_active_user, get_current_superuser

router = APIRouter()


@router.get("/", response_model=list[Product])
async def read_products(
    skip: int = 0,
    limit: int = 100,
) -> Any:
    async with async_session_maker() as db:
        products = await get_products(db, skip=skip, limit=limit)
        return products


@router.get("/{product_id}", response_model=Product)
async def read_product(
    product_id: uuid.UUID,
) -> Any:
    async with async_session_maker() as db:
        product = await get_product(db, product_id)
        if not product:
            raise HTTPException(
                status_code=404, detail="Product not found"
            )
        return product


@router.post("/", response_model=Product)
async def create_product_endpoint(
    product_create: ProductCreate,
    current_user = Depends(get_current_superuser),
) -> Any:
    async with async_session_maker() as db:
        product = await create_product(db, product_create)
        return product


@router.put("/{product_id}", response_model=Product)
async def update_product_endpoint(
    product_id: uuid.UUID,
    product_update: ProductUpdate,
    current_user = Depends(get_current_superuser),
) -> Any:
    async with async_session_maker() as db:
        product = await update_product(db, product_id, product_update)
        if not product:
            raise HTTPException(
                status_code=404, detail="Product not found"
            )
        return product


@router.delete("/{product_id}")
async def delete_product_endpoint(
    product_id: uuid.UUID,
    current_user = Depends(get_current_superuser),
) -> Any:
    async with async_session_maker() as db:
        success = await delete_product(db, product_id)
        if not success:
            raise HTTPException(
                status_code=404, detail="Product not found"
            )
        return {"message": "Product deleted successfully"}
