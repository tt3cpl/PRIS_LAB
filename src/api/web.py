from typing import Any

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.db.session import async_session_maker
from src.models.product import Product
from src.models.review import Review
from src.dependencies import get_current_active_user
from src.schemas.user import User

router = APIRouter()
templates = Jinja2Templates(directory="src/templates")


@router.get("/products", response_class=HTMLResponse)
async def products_page(request: Request) -> Any:
    """Products listing page"""
    async with async_session_maker() as db:
        result = await db.execute(
            select(Product).order_by(Product.average_rating.desc())
        )
        products = result.scalars().all()
        
        product_list = []
        for product in products:
            product_list.append({
                "id": str(product.id),
                "name": product.name,
                "description": product.description,
                "average_rating": float(product.average_rating) if product.average_rating else 0.0,
                "reviews_count": int(product.reviews_count) if product.reviews_count else 0
            })
    
    return templates.TemplateResponse("products.html", {
        "request": request,
        "products": product_list
    })


@router.get("/products/{product_id}", response_class=HTMLResponse)
async def product_detail_page(request: Request, product_id: str) -> Any:
    """Product detail page with reviews"""
    import uuid
    
    try:
        product_uuid = uuid.UUID(product_id)
    except ValueError:
        return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
    
    async with async_session_maker() as db:
        # Get product
        product_result = await db.execute(
            select(Product).where(Product.id == product_uuid)
        )
        product = product_result.scalar_one_or_none()
        
        if not product:
            return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
        
        # Get reviews
        from sqlalchemy.orm import joinedload
        
        reviews_result = await db.execute(
            select(Review)
            .options(joinedload(Review.author))
            .where(Review.product_id == product_uuid)
            .order_by(Review.created_at.desc())
        )
        reviews = reviews_result.scalars().all()
        
        product_data = {
            "id": str(product.id),
            "name": product.name,
            "description": product.description,
            "average_rating": float(product.average_rating),
            "reviews_count": int(product.reviews_count)
        }
        
        reviews_list = []
        for review in reviews:
            reviews_list.append({
                "id": str(review.id),
                "text": review.text,
                "rating": int(review.rating),
                "sentiment": review.sentiment,
                "created_at": review.created_at.isoformat() if review.created_at else None,
                "author_email": review.author.email if review.author else "Unknown"
            })
    
    return templates.TemplateResponse("product_detail.html", {
        "request": request,
        "product": product_data,
        "reviews": reviews_list
    })


@router.get("/analytics", response_class=HTMLResponse)
async def analytics_page(request: Request) -> Any:
    """Analytics dashboard page"""
    import httpx
    
    try:
        async with httpx.AsyncClient() as client:
            # Get overview analytics
            overview_response = await client.get(f"{request.base_url}api/v1/analytics/overview")
            overview_data = overview_response.json() if overview_response.status_code == 200 else {}
            
            # Get detailed analytics for each product
            products_response = await client.get(f"{request.base_url}api/v1/products/")
            products = products_response.json() if products_response.status_code == 200 else []
            
            product_analytics = []
            for product in products:
                detail_response = await client.get(f"{request.base_url}api/v1/analytics/products/{product['id']}")
                if detail_response.status_code == 200:
                    detail_data = detail_response.json()
                    product_analytics.append(detail_data)
    except Exception as e:
        print(f"Analytics error: {e}")
        overview_data = {}
        product_analytics = []
    
    return templates.TemplateResponse("analytics.html", {
        "request": request,
        "overview": overview_data,
        "product_analytics": product_analytics
    })


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> Any:
    """Login page"""
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request) -> Any:
    """Register page"""
    return templates.TemplateResponse("register.html", {"request": request})


@router.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request, current_user: User = Depends(get_current_active_user)) -> Any:
    """User profile page with their reviews"""
    from sqlalchemy.orm import joinedload
    
    async with async_session_maker() as db:
        # Get user's reviews
        reviews_result = await db.execute(
            select(Review)
            .options(joinedload(Review.product))
            .where(Review.author_id == current_user.id)
            .order_by(Review.created_at.desc())
        )
        reviews = reviews_result.scalars().all()
        
        reviews_list = []
        for review in reviews:
            reviews_list.append({
                "id": str(review.id),
                "text": review.text,
                "rating": int(review.rating),
                "sentiment": review.sentiment,
                "created_at": review.created_at.isoformat() if review.created_at else None,
                "product_name": review.product.name if review.product else "Unknown"
            })
    
    return templates.TemplateResponse("profile.html", {
        "request": request,
        "user": current_user,
        "reviews": reviews_list
    })
