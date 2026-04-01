import asyncio
from sqlalchemy import text, func
from celery import Celery

from src.core.celery_app import celery_app
from src.db.session import async_session_maker


@celery_app.task(bind=True)
def update_product_rating_task(self, product_id: str) -> str:
    """Update product rating asynchronously"""
    async def update_rating():
        async with async_session_maker() as db:
            try:
                # Calculate new rating
                result = await db.execute(
                    text("""
                        SELECT AVG(rating) as avg_rating, COUNT(id) as count 
                        FROM reviews 
                        WHERE product_id = :product_id
                    """),
                    {"product_id": product_id}
                )
                rating_data = result.first()
                
                if rating_data and rating_data.count > 0:
                    # Update product
                    await db.execute(
                        text("UPDATE products SET average_rating = :avg_rating, reviews_count = :count WHERE id = :product_id"),
                        {
                            "avg_rating": float(rating_data.avg_rating),
                            "count": int(rating_data.count),
                            "product_id": product_id
                        }
                    )
                    await db.commit()
                    
                    return f"Rating updated for product {product_id}: {rating_data.avg_rating} ({rating_data.count} reviews)"
                else:
                    # No reviews, set to 0
                    await db.execute(
                        text("UPDATE products SET average_rating = 0, reviews_count = 0 WHERE id = :product_id"),
                        {"product_id": product_id}
                    )
                    await db.commit()
                    
                    return f"Rating reset for product {product_id}: no reviews"
                    
            except Exception as e:
                await db.rollback()
                return f"Error updating rating for product {product_id}: {str(e)}"
    
    return asyncio.run(update_rating())
