import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models.review import Review
from src.models.product import Product
from src.schemas.review import ReviewCreate, ReviewUpdate
from src.services.product_service import update_product_rating
from src.core.celery_app import celery_app


async def get_review(db: AsyncSession, review_id: uuid.UUID) -> Review | None:
    result = await db.execute(
        select(Review).where(Review.id == review_id)
    )
    return result.scalar_one_or_none()


async def get_reviews_by_product(
    db: AsyncSession, product_id: uuid.UUID, skip: int = 0, limit: int = 100
) -> list[Review]:
    result = await db.execute(
        select(Review)
        .where(Review.product_id == product_id)
        .offset(skip)
        .limit(limit)
        .order_by(Review.created_at.desc())
    )
    return result.scalars().all()


async def get_reviews_by_user(
    db: AsyncSession, author_id: uuid.UUID, skip: int = 0, limit: int = 100
) -> list[Review]:
    result = await db.execute(
        select(Review)
        .where(Review.author_id == author_id)
        .offset(skip)
        .limit(limit)
        .order_by(Review.created_at.desc())
    )
    return result.scalars().all()


async def create_review(
    db: AsyncSession, review_create: ReviewCreate, author_id: uuid.UUID
) -> Review:
    # Check if product exists
    product_result = await db.execute(
        select(Product).where(Product.id == review_create.product_id)
    )
    product = product_result.scalar_one_or_none()
    if not product:
        raise ValueError("Product not found")
    
    db_review = Review(
        text=review_create.text,
        rating=review_create.rating,
        product_id=review_create.product_id,
        author_id=author_id,
    )
    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)
    
    # Update product rating
    await update_product_rating(db, review_create.product_id)
    
    # Trigger sentiment analysis asynchronously
    try:
        celery_app.send_task('src.tasks.sentiment_task.analyze_sentiment_task', args=[str(db_review.id)])
    except Exception as e:
        # Log error but don't fail the review creation
        print(f"Failed to trigger sentiment analysis: {e}")
    
    # Refresh the review to get the updated product rating
    await db.refresh(db_review)
    
    return db_review


async def update_review(
    db: AsyncSession, review_id: uuid.UUID, review_update: ReviewUpdate, user_id: uuid.UUID
) -> Review | None:
    review = await get_review(db, review_id)
    if not review:
        return None
    
    # Check if user is the author
    if review.author_id != user_id:
        raise ValueError("Not authorized to update this review")
    
    update_data = review_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(review, field, value)
    
    await db.commit()
    await db.refresh(review)
    
    # Update product rating
    await update_product_rating(db, review.product_id)
    
    return review


async def delete_review(db: AsyncSession, review_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    review = await get_review(db, review_id)
    if not review:
        return False
    
    # Check if user is the author
    if review.author_id != user_id:
        raise ValueError("Not authorized to delete this review")
    
    product_id = review.product_id
    
    await db.delete(review)
    await db.commit()
    
    # Update product rating
    await update_product_rating(db, product_id)
    
    return True
