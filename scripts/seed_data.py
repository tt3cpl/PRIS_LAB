#!/usr/bin/env python3
"""Seed database with test data"""

import asyncio
import sys
import os
import uuid

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.db.session import async_session_maker
from src.services.auth_service import create_user, get_user_by_email
from src.services.product_service import create_product
from src.services.review_service import create_review
from src.schemas.user import UserCreate
from src.schemas.product import ProductCreate
from src.schemas.review import ReviewCreate


async def seed_data():
    """Seed database with test data"""
    async with async_session_maker() as db:
        # Create test users
        users_data = [
            {"email": "user1@example.com", "password": "password123"},
            {"email": "user2@example.com", "password": "password123"},
            {"email": "user3@example.com", "password": "password123"},
        ]
        
        users = []
        for user_data in users_data:
            existing_user = await get_user_by_email(db, user_data["email"])
            if not existing_user:
                user_create = UserCreate(**user_data)
                user = await create_user(db, user_create)
                users.append(user)
                print(f"Created user: {user.email}")
            else:
                users.append(existing_user)
                print(f"User already exists: {existing_user.email}")
        
        # Create test products
        products_data = [
            {
                "name": "iPhone 15 Pro",
                "description": "Latest iPhone with advanced camera system and A17 Pro chip"
            },
            {
                "name": "MacBook Air M2",
                "description": "Thin and light laptop with M2 chip and all-day battery life"
            },
            {
                "name": "AirPods Pro",
                "description": "Wireless earbuds with active noise cancellation"
            },
            {
                "name": "iPad Air",
                "description": "Versatile tablet with M1 chip and Liquid Retina display"
            },
            {
                "name": "Apple Watch Series 9",
                "description": "Advanced health and fitness tracking with new features"
            },
        ]
        
        products = []
        for product_data in products_data:
            product_create = ProductCreate(**product_data)
            product = await create_product(db, product_create)
            products.append(product)
            print(f"Created product: {product.name}")
        
        # Create test reviews
        reviews_data = [
            {
                "text": "Отличный телефон! Камера просто супер, очень доволен покупкой.",
                "rating": 5,
                "product_id": products[0].id,
                "author_id": users[0].id,
            },
            {
                "text": "Хороший ноутбук, но немного дороговато за эти характеристики.",
                "rating": 4,
                "product_id": products[1].id,
                "author_id": users[1].id,
            },
            {
                "text": "Наушники просто класс! Шумоподавление работает отлично.",
                "rating": 5,
                "product_id": products[2].id,
                "author_id": users[2].id,
            },
            {
                "text": "Планшет хороший, но ожидал большего от производительности.",
                "rating": 3,
                "product_id": products[3].id,
                "author_id": users[0].id,
            },
            {
                "text": "Умные часы - это просто необходимо! Отслеживание здоровья на высоте.",
                "rating": 5,
                "product_id": products[4].id,
                "author_id": users[1].id,
            },
            {
                "text": "iPhone разочаровал. Батарея садится слишком быстро.",
                "rating": 2,
                "product_id": products[0].id,
                "author_id": users[2].id,
            },
            {
                "text": "MacBook Air - идеальный баланс портативности и мощности.",
                "rating": 5,
                "product_id": products[1].id,
                "author_id": users[0].id,
            },
            {
                "text": "AirPods дорогие, но качество звука стоит этих денег.",
                "rating": 4,
                "product_id": products[2].id,
                "author_id": users[1].id,
            },
        ]
        
        for review_data in reviews_data:
            review_create = ReviewCreate(
                text=review_data["text"],
                rating=review_data["rating"],
                product_id=review_data["product_id"]
            )
            try:
                review = await create_review(db, review_create, review_data["author_id"])
                print(f"Created review for product {review.product_id}")
            except Exception as e:
                print(f"Error creating review: {e}")
        
        print("\nDatabase seeded successfully!")
        print("\nTest users:")
        for user in users:
            print(f"  {user.email}")
        
        print("\nTest products:")
        for product in products:
            print(f"  {product.name} - Rating: {product.average_rating} ({product.reviews_count} reviews)")


if __name__ == "__main__":
    asyncio.run(seed_data())
