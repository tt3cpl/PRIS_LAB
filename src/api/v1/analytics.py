import uuid
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.db.session import async_session_maker
from src.models.review import Review
from src.models.product import Product

router = APIRouter()


@router.get("/products/{product_id}")
async def get_product_analytics(product_id: uuid.UUID) -> Any:
    """Get detailed analytics for a product"""
    async with async_session_maker() as db:
        # Get product info
        product_result = await db.execute(
            select(Product).where(Product.id == product_id)
        )
        product = product_result.scalar_one_or_none()
        
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Get rating distribution
        rating_dist_result = await db.execute(
            select(
                Review.rating,
                func.count(Review.id).label('count')
            ).where(Review.product_id == product_id)
            .group_by(Review.rating)
            .order_by(Review.rating)
        )
        rating_distribution = {str(rating): count for rating, count in rating_dist_result}
        
        # Get sentiment distribution
        sentiment_result = await db.execute(
            select(
                Review.sentiment,
                func.count(Review.id).label('count')
            ).where(Review.product_id == product_id)
            .group_by(Review.sentiment)
        )
        sentiment_distribution = {sentiment or "undefined": count for sentiment, count in sentiment_result}
        
        # Get recent reviews trend (last 7 days)
        recent_trend_result = await db.execute(
            select(
                func.date(Review.created_at).label('date'),
                func.count(Review.id).label('count')
            ).where(
                Review.product_id == product_id,
                Review.created_at >= func.current_date() - 7
            )
            .group_by(func.date(Review.created_at))
            .order_by(func.date(Review.created_at))
        )
        recent_trend = {str(date): count for date, count in recent_trend_result}
        
        return {
            "product": {
                "id": str(product.id),
                "name": product.name,
                "average_rating": product.average_rating,
                "reviews_count": product.reviews_count
            },
            "rating_distribution": rating_distribution,
            "sentiment_distribution": sentiment_distribution,
            "recent_trend": recent_trend
        }


@router.get("/overview")
async def get_overview_analytics() -> Any:
    """Get overall system analytics"""
    async with async_session_maker() as db:
        # Total counts
        total_products_result = await db.execute(select(func.count(Product.id)))
        total_products = total_products_result.scalar()
        
        total_reviews_result = await db.execute(select(func.count(Review.id)))
        total_reviews = total_reviews_result.scalar()
        
        # Average rating across all products
        avg_rating_result = await db.execute(select(func.avg(Product.average_rating)))
        avg_rating = avg_rating_result.scalar() or 0
        
        # Top rated products
        top_products_result = await db.execute(
            select(Product)
            .where(Product.reviews_count > 0)
            .order_by(Product.average_rating.desc())
            .limit(5)
        )
        top_products = [
            {
                "id": str(p.id),
                "name": p.name,
                "average_rating": p.average_rating,
                "reviews_count": p.reviews_count
            }
            for p in top_products_result.scalars().all()
        ]
        
        # Recent activity
        recent_reviews_result = await db.execute(
            select(func.count(Review.id))
            .where(Review.created_at >= func.current_date() - 7)
        )
        recent_reviews = recent_reviews_result.scalar()
        
        return {
            "overview": {
                "total_products": total_products,
                "total_reviews": total_reviews,
                "average_rating": round(avg_rating, 2),
                "recent_reviews_7_days": recent_reviews
            },
            "top_products": top_products
        }
