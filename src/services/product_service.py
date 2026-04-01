import uuid
import datetime

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from sqlalchemy.orm import selectinload

from src.models.product import Product
from src.models.review import Review
from src.schemas.product import ProductCreate, ProductUpdate


async def get_product(db: AsyncSession, product_id: uuid.UUID) -> Product | None:
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    return result.scalar_one_or_none()


async def get_products(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> list[Product]:
    result = await db.execute(
        select(Product).offset(skip).limit(limit).order_by(Product.created_at.desc())
    )
    return result.scalars().all()


async def create_product(db: AsyncSession, product_create: ProductCreate) -> Product:
    db_product = Product(
        name=product_create.name,
        description=product_create.description,
    )
    db.add(db_product)
    await db.commit()
    await db.refresh(db_product)
    return db_product


async def update_product(
    db: AsyncSession, product_id: uuid.UUID, product_update: ProductUpdate
) -> Product | None:
    product = await get_product(db, product_id)
    if not product:
        return None
    
    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)
    
    await db.commit()
    await db.refresh(product)
    return product


async def delete_product(db: AsyncSession, product_id: uuid.UUID) -> bool:
    product = await get_product(db, product_id)
    if not product:
        return False
    
    await db.delete(product)
    await db.commit()
    return True


async def update_product_rating(db: AsyncSession, product_id: uuid.UUID) -> Product | None:
    """Update product rating based on reviews"""
    # Calculate new rating
    result = await db.execute(
        select(
            func.avg(Review.rating).label("avg_rating"),
            func.count(Review.id).label("count")
        ).where(Review.product_id == product_id)
    )
    rating_data = result.first()
    
    if rating_data and rating_data.count > 0:
        # Update product
        await db.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(
                average_rating=float(rating_data.avg_rating),
                reviews_count=int(rating_data.count),
                updated_at=datetime.datetime.utcnow()
            )
        )
        await db.commit()
        
        # Get updated product
        result = await db.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()
    else:
        # No reviews, set to 0
        await db.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(
                average_rating=0.0,
                reviews_count=0,
                updated_at=datetime.datetime.utcnow()
            )
        )
        await db.commit()
        
        # Get updated product
        result = await db.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()
