#!/usr/bin/env python3
"""Test API endpoints"""

import asyncio
import httpx
import json
from typing import Dict, Any


class APITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None
        self.headers = {}
    
    async def register_user(self, email: str, password: str) -> Dict[str, Any]:
        """Register a new user"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/register",
                json={"email": email, "password": password}
            )
            return response.json()
    
    async def login(self, email: str, password: str) -> Dict[str, Any]:
        """Login and get tokens"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/login",
                data={"username": email, "password": password}
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.refresh_token = data["refresh_token"]
                self.headers = {"Authorization": f"Bearer {self.access_token}"}
            return response.json()
    
    async def get_current_user(self) -> Dict[str, Any]:
        """Get current user info"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/auth/me",
                headers=self.headers
            )
            return response.json()
    
    async def get_products(self) -> Dict[str, Any]:
        """Get all products"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/api/v1/products/")
            return response.json()
    
    async def create_product(self, name: str, description: str) -> Dict[str, Any]:
        """Create a new product (admin only)"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/products/",
                json={"name": name, "description": description},
                headers=self.headers
            )
            return response.json()
    
    async def create_review(self, product_id: str, text: str, rating: int) -> Dict[str, Any]:
        """Create a new review"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/reviews/",
                json={
                    "product_id": product_id,
                    "text": text,
                    "rating": rating
                },
                headers=self.headers
            )
            return response.json()
    
    async def get_product_reviews(self, product_id: str) -> Dict[str, Any]:
        """Get reviews for a product"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/reviews/product/{product_id}"
            )
            return response.json()
    
    async def get_my_reviews(self) -> Dict[str, Any]:
        """Get current user's reviews"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/reviews/my",
                headers=self.headers
            )
            return response.json()


async def test_api():
    """Run API tests"""
    tester = APITester()
    
    print("🧪 Testing Review Analytics API")
    print("=" * 50)
    
    # Test registration
    print("\n1. Testing user registration...")
    try:
        result = await tester.register_user("test@example.com", "testpassword")
        print(f"✅ Registration successful: {result['email']}")
    except Exception as e:
        print(f"❌ Registration failed: {e}")
    
    # Test login
    print("\n2. Testing user login...")
    try:
        result = await tester.login("test@example.com", "testpassword")
        print(f"✅ Login successful: {result['token_type']}")
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return
    
    # Test getting current user
    print("\n3. Testing get current user...")
    try:
        result = await tester.get_current_user()
        print(f"✅ Current user: {result['email']}")
    except Exception as e:
        print(f"❌ Get current user failed: {e}")
    
    # Test getting products
    print("\n4. Testing get products...")
    try:
        result = await tester.get_products()
        print(f"✅ Found {len(result)} products")
        for product in result[:3]:  # Show first 3
            print(f"   - {product['name']} (Rating: {product['average_rating']})")
    except Exception as e:
        print(f"❌ Get products failed: {e}")
    
    # Test creating a review (if we have products)
    products = await tester.get_products()
    if products:
        print("\n5. Testing create review...")
        try:
            result = await tester.create_review(
                product_id=products[0]["id"],
                text="Отличный продукт! Очень доволен покупкой.",
                rating=5
            )
            print(f"✅ Review created: {result['id']}")
        except Exception as e:
            print(f"❌ Create review failed: {e}")
        
        # Test getting product reviews
        print("\n6. Testing get product reviews...")
        try:
            result = await tester.get_product_reviews(products[0]["id"])
            print(f"✅ Found {len(result)} reviews for {products[0]['name']}")
            for review in result[:2]:  # Show first 2
                print(f"   - Rating: {review['rating']}, Text: {review['text'][:50]}...")
        except Exception as e:
            print(f"❌ Get product reviews failed: {e}")
        
        # Test getting user's reviews
        print("\n7. Testing get my reviews...")
        try:
            result = await tester.get_my_reviews()
            print(f"✅ Found {len(result)} reviews by current user")
            for review in result:
                print(f"   - Rating: {review['rating']}, Text: {review['text'][:50]}...")
        except Exception as e:
            print(f"❌ Get my reviews failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API testing completed!")


if __name__ == "__main__":
    asyncio.run(test_api())
