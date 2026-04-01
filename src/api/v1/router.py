from fastapi import APIRouter

from src.api.v1 import auth, products, reviews, analytics

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
