#!/usr/bin/env python3
"""Demo script for Review Analytics MVP"""

import asyncio
import httpx
import json
import time


class ReviewAnalyticsDemo:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.tokens = {}
    
    async def register_and_login_users(self):
        """Register and login test users"""
        users = [
            {"email": "alice@example.com", "password": "alice123"},
            {"email": "bob@example.com", "password": "bob123"},
            {"email": "charlie@example.com", "password": "charlie123"}
        ]
        
        async with httpx.AsyncClient() as client:
            for user in users:
                # Register
                try:
                    response = await client.post(
                        f"{self.base_url}/api/v1/auth/register",
                        json=user
                    )
                    if response.status_code == 200:
                        print(f"✅ Registered: {user['email']}")
                except:
                    pass
                
                # Login
                response = await client.post(
                    f"{self.base_url}/api/v1/auth/login",
                    data={"username": user["email"], "password": user["password"]}
                )
                if response.status_code == 200:
                    data = response.json()
                    self.tokens[user["email"]] = data["access_token"]
                    print(f"✅ Logged in: {user['email']}")
    
    async def create_diverse_reviews(self):
        """Create reviews with different sentiments"""
        reviews_data = [
            {
                "user": "alice@example.com",
                "product_index": 0,  # iPhone 15 Pro
                "text": "Просто превосходный телефон! Камера снимает как профессиональная, скорость поражает. Очень доволен покупкой!",
                "rating": 5
            },
            {
                "user": "bob@example.com", 
                "product_index": 1,  # MacBook Air M2
                "text": "Ноутбук хороший, но цена слишком высокая за эти характеристики. Ожидал большего за эти деньги.",
                "rating": 3
            },
            {
                "user": "charlie@example.com",
                "product_index": 2,  # AirPods Pro
                "text": "Наушники - это просто космос! Шумоподавление работает идеально, звук чистый. Рекомендую всем!",
                "rating": 5
            },
            {
                "user": "alice@example.com",
                "product_index": 1,  # MacBook Air M2
                "text": "Работает отлично, батарея держит весь день. Идеальный выбор для работы и учебы.",
                "rating": 4
            },
            {
                "user": "bob@example.com",
                "product_index": 0,  # iPhone 15 Pro
                "text": "Телефон нормально работает, но есть проблемы с перегревом при играх. Батарея могла бы быть лучше.",
                "rating": 3
            },
            {
                "user": "charlie@example.com",
                "product_index": 3,  # iPad Air
                "text": "Планшет разочаровал. Производительность не соответствует цене, приложения часто зависают.",
                "rating": 2
            }
        ]
        
        # Get products first
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/api/v1/products/")
            products = response.json()
            
            for review_data in reviews_data:
                product = products[review_data["product_index"]]
                token = self.tokens[review_data["user"]]
                
                response = await client.post(
                    f"{self.base_url}/api/v1/reviews/",
                    json={
                        "product_id": product["id"],
                        "text": review_data["text"],
                        "rating": review_data["rating"]
                    },
                    headers={"Authorization": f"Bearer {token}"}
                )
                
                if response.status_code == 200:
                    print(f"✅ Review created by {review_data['user']} for {product['name']}")
    
    async def wait_for_sentiment_analysis(self):
        """Wait for sentiment analysis tasks to complete"""
        print("⏳ Waiting for sentiment analysis to complete...")
        await asyncio.sleep(5)
    
    async def show_analytics(self):
        """Show analytics results"""
        async with httpx.AsyncClient() as client:
            # Get overview
            response = await client.get(f"{self.base_url}/api/v1/analytics/overview")
            if response.status_code == 200:
                overview = response.json()
                print("\n📊 OVERVIEW ANALYTICS")
                print(f"Total Products: {overview['overview']['total_products']}")
                print(f"Total Reviews: {overview['overview']['total_reviews']}")
                print(f"Average Rating: {overview['overview']['average_rating']}")
                print(f"Recent Reviews (7 days): {overview['overview']['recent_reviews_7_days']}")
                
                print("\n🏆 TOP PRODUCTS:")
                for i, product in enumerate(overview['top_products'], 1):
                    print(f"{i}. {product['name']} - Rating: {product['average_rating']} ({product['reviews_count']} reviews)")
            
            # Get detailed analytics for top product
            if overview['top_products']:
                top_product_id = overview['top_products'][0]['id']
                response = await client.get(f"{self.base_url}/api/v1/analytics/products/{top_product_id}")
                if response.status_code == 200:
                    analytics = response.json()
                    print(f"\n📈 DETAILED ANALYTICS: {analytics['product']['name']}")
                    print(f"Average Rating: {analytics['product']['average_rating']}")
                    print(f"Total Reviews: {analytics['product']['reviews_count']}")
                    
                    print("\nRating Distribution:")
                    for rating, count in analytics['rating_distribution'].items():
                        print(f"  {rating} stars: {count} reviews")
                    
                    print("\nSentiment Distribution:")
                    for sentiment, count in analytics['sentiment_distribution'].items():
                        print(f"  {sentiment}: {count} reviews")
    
    async def show_recent_reviews(self):
        """Show recent reviews with sentiment analysis"""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/api/v1/products/")
            products = response.json()
            
            print("\n📝 RECENT REVIEWS WITH SENTIMENT ANALYSIS:")
            
            for product in products[:3]:  # Show first 3 products
                response = await client.get(f"{self.base_url}/api/v1/reviews/product/{product['id']}")
                reviews = response.json()
                
                print(f"\n{product['name']} (Rating: {product['average_rating']:.1f}):")
                for review in reviews[-2:]:  # Show last 2 reviews
                    sentiment = review.get('sentiment', 'undefined')
                    sentiment_emoji = {"positive": "😊", "negative": "😞", "neutral": "😐", "undefined": "⏳"}.get(sentiment, "❓")
                    print(f"  {sentiment_emoji} Rating: {review['rating']}/5 - {review['text'][:60]}... [{sentiment}]")
    
    async def run_demo(self):
        """Run complete demo"""
        print("🚀 Starting Review Analytics Demo")
        print("=" * 50)
        
        await self.register_and_login_users()
        await self.create_diverse_reviews()
        await self.wait_for_sentiment_analysis()
        await self.show_analytics()
        await self.show_recent_reviews()
        
        print("\n" + "=" * 50)
        print("🎉 Demo completed!")
        print("\n🌐 Web Interface: http://localhost:8000")
        print("📚 API Documentation: http://localhost:8000/docs")
        print("📊 Analytics API: http://localhost:8000/api/v1/analytics/overview")


if __name__ == "__main__":
    demo = ReviewAnalyticsDemo()
    asyncio.run(demo.run_demo())
