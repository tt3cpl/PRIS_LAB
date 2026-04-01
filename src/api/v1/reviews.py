import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import async_session_maker
from src.schemas.review import Review, ReviewCreate, ReviewUpdate
from src.services.review_service import (
    get_review,
    get_reviews_by_product,
    get_reviews_by_user,
    create_review,
    update_review,
    delete_review,
)
from src.dependencies import get_current_active_user

router = APIRouter()


@router.get("/product/{product_id}", response_model=list[Review])
async def read_reviews_by_product(
    product_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    async with async_session_maker() as db:
        reviews = await get_reviews_by_product(db, product_id, skip=skip, limit=limit)
        return reviews


@router.get("/my", response_model=list[Review])
async def read_my_reviews(
    skip: int = 0,
    limit: int = 100,
    current_user = Depends(get_current_active_user),
) -> Any:
    async with async_session_maker() as db:
        reviews = await get_reviews_by_user(db, current_user.id, skip=skip, limit=limit)
        return reviews


@router.post("/", response_model=Review)
async def create_review_endpoint(
    review_create: ReviewCreate,
    current_user = Depends(get_current_active_user),
) -> Any:
    async with async_session_maker() as db:
        try:
            review = await create_review(db, review_create, current_user.id)
            return review
        except ValueError as e:
            raise HTTPException(
                status_code=400, detail=str(e)
            )


@router.put("/{review_id}", response_model=Review)
async def update_review_endpoint(
    review_id: uuid.UUID,
    review_update: ReviewUpdate,
    current_user = Depends(get_current_active_user),
) -> Any:
    async with async_session_maker() as db:
        try:
            review = await update_review(db, review_id, review_update, current_user.id)
            if not review:
                raise HTTPException(
                    status_code=404, detail="Review not found"
                )
            return review
        except ValueError as e:
            raise HTTPException(
                status_code=400, detail=str(e)
            )


@router.delete("/{review_id}")
async def delete_review_endpoint(
    review_id: uuid.UUID,
    current_user = Depends(get_current_active_user),
) -> Any:
    async with async_session_maker() as db:
        try:
            success = await delete_review(db, review_id, current_user.id)
            if not success:
                raise HTTPException(
                    status_code=404, detail="Review not found"
                )
            return {"message": "Review deleted successfully"}
        except ValueError as e:
            raise HTTPException(
                status_code=400, detail=str(e)
            )
