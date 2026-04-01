#!/usr/bin/env python3
"""Test review creation and rating update flow"""

import asyncio
import httpx


async def test_review_flow():
    base_url = "http://localhost:8000"
    
    async with httpx.AsyncClient() as client:
        print("🧪 Тестирование потока создания отзыва")
        print("=" * 50)
        
        # Get first product
        response = await client.get(f"{base_url}/api/v1/products/")
        products = response.json()
        
        if not products:
            print("❌ Нет продуктов для тестирования")
            return
        
        product = products[0]
        print(f"📱 Выбран продукт: {product['name']}")
        print(f"📊 Текущий рейтинг: {product['average_rating']:.2f} ({product['reviews_count']} отзывов)")
        
        # Login as user
        response = await client.post(
            f"{base_url}/api/v1/auth/login",
            data={"username": "alex.petrov@example.com", "password": "password123"}
        )
        
        if response.status_code != 200:
            print("❌ Не удалось войти")
            return
        
        data = response.json()
        token = data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ Вход выполнен")
        
        # Create review
        review_data = {
            "product_id": product["id"],
            "text": "Тестовый отзыв! Отличный продукт, очень доволен покупкой. Рекомендую всем друзьям.",
            "rating": 5
        }
        
        response = await client.post(
            f"{base_url}/api/v1/reviews/",
            json=review_data,
            headers=headers
        )
        
        if response.status_code != 200:
            print(f"❌ Ошибка создания отзыва: {response.text}")
            return
        
        review = response.json()
        print(f"✅ Отзыв создан: {review['text'][:50]}...")
        
        # Wait a bit for rating update
        await asyncio.sleep(2)
        
        # Check updated product rating
        response = await client.get(f"{base_url}/api/v1/products/{product['id']}")
        updated_product = response.json()
        
        print(f"📊 Обновленный рейтинг: {updated_product['average_rating']:.2f} ({updated_product['reviews_count']} отзывов)")
        
        # Calculate expected rating
        old_total = product['average_rating'] * product['reviews_count']
        new_total = old_total + 5
        new_count = product['reviews_count'] + 1
        expected_rating = new_total / new_count
        
        print(f"🧮 Ожидаемый рейтинг: {expected_rating:.2f}")
        
        # Check if rating updated correctly
        if abs(updated_product['average_rating'] - expected_rating) < 0.01:
            print("✅ Рейтинг обновлен корректно!")
        else:
            print("❌ Рейтинг обновлен некорректно!")
        
        # Test sentiment analysis
        print(f"🤖 Анализ тональности: {review.get('sentiment', 'анализируется...')}")
        
        print("\n🎉 Тест завершен!")


if __name__ == "__main__":
    asyncio.run(test_review_flow())
