#!/usr/bin/env python3
"""Create realistic reviews"""

import asyncio
import httpx
import random


async def create_realistic_reviews():
    base_url = "http://localhost:8000"
    
    # User credentials
    users = [
        {"email": "alex.petrov@example.com", "password": "password123"},
        {"email": "maria.ivanova@example.com", "password": "password123"},
        {"email": "dmitry.sokolov@example.com", "password": "password123"},
        {"email": "elena.kuznetsova@example.com", "password": "password123"},
        {"email": "sergey.mikhailov@example.com", "password": "password123"},
        {"email": "anna.belogolova@example.com", "password": "password123"},
        {"email": "pavel.vorobev@example.com", "password": "password123"},
        {"email": "olga.novikova@example.com", "password": "password123"}
    ]
    
    # Review texts
    review_texts = {
        "positive": [
            "Просто превосходно! Качество на высшем уровне, очень доволен покупкой.",
            "Отличный продукт, рекомендую всем. Работает как часы.",
            "Потрясающее качество! Превзошел все мои ожидания.",
            "Идеально! Никаких нареканий, деньги потрачены не зря.",
            "Великолепно! Это лучшая покупка за последний год.",
            "Просто космос! Обязательно купите, не пожалеете.",
            "Супер! Все работает идеально, очень качественно.",
            "Класс! Отличное соотношение цены и качества.",
            "Прекрасно! Очень рад покупке, спасибо производителям.",
            "Замечательно! Продукт высокого качества, рекомендую."
        ],
        "negative": [
            "Ужасно! Полное разочарование, деньги на ветер.",
            "Очень плохо, не рекомендую. Много недостатков.",
            "Разочарован. Ожидал большего за эти деньги.",
            "Плохое качество, постоянно что-то не работает.",
            "Не стоит своих денег. Лучше найдите альтернативу.",
            "Ужасное качество! Жалею о покупке.",
            "Очень разочарован. Продукт не соответствует описанию.",
            "Плохо. Много проблем, не советую покупать.",
            "Ужасно! Постоянно ломается, сервис не помогает.",
            "Разочарование. Качество ниже плинтуса."
        ],
        "neutral": [
            "Нормально. Работает, но без восторгов.",
            "Средний продукт. Есть и плюсы, и минусы.",
            "Так себе. Ожидал большего, но в целом сойдет.",
            "Обычный продукт. Ничего особенного.",
            "Неплохо, но могло бы и лучше.",
            "Средненько. За свою цену нормально.",
            "Нормально. Есть над чем работать.",
            "Так себе. Не плохой, но и не хороший.",
            "Обычно. Стандартное качество за свои деньги.",
            "Нейтрально. Есть что улучшить."
        ]
    }
    
    async with httpx.AsyncClient() as client:
        # Get products
        response = await client.get(f"{base_url}/api/v1/products/")
        products = response.json()
        
        print(f"📱 Найдено продуктов: {len(products)}")
        
        # Login users
        user_tokens = []
        for user in users:
            response = await client.post(
                f"{base_url}/api/v1/auth/login",
                data={"username": user["email"], "password": user["password"]}
            )
            if response.status_code == 200:
                data = response.json()
                user_tokens.append({
                    "email": user["email"],
                    "token": data["access_token"]
                })
                print(f"✅ Вход: {user['email']}")
        
        # Create reviews
        review_count = 0
        for product in products:
            # Create 3-7 reviews per product
            num_reviews = random.randint(3, 7)
            
            for i in range(num_reviews):
                user = random.choice(user_tokens)
                sentiment = random.choice(["positive", "neutral", "negative"])
                
                # Adjust rating based on sentiment
                if sentiment == "positive":
                    rating = random.choice([4, 5, 5])
                elif sentiment == "negative":
                    rating = random.choice([1, 2, 1])
                else:
                    rating = random.choice([3, 3, 4])
                
                text = random.choice(review_texts[sentiment])
                
                # Add some variation
                if random.random() < 0.3:
                    text += f" Пользуюсь уже {random.randint(1, 6)} месяцев."
                if random.random() < 0.2:
                    text += f" Купил по акции, стоило {random.randint(5000, 50000)} рублей."
                
                response = await client.post(
                    f"{base_url}/api/v1/reviews/",
                    json={
                        "product_id": product["id"],
                        "text": text,
                        "rating": rating
                    },
                    headers={"Authorization": f"Bearer {user['token']}"}
                )
                
                if response.status_code == 200:
                    review_count += 1
                    print(f"✅ Отзыв создан: {product['name'][:20]}... - {rating}/5 ({sentiment})")
                else:
                    print(f"❌ Ошибка: {response.text}")
        
        print(f"\n📝 Всего создано отзывов: {review_count}")
        
        # Wait for sentiment analysis
        print("⏳ Ожидание анализа тональности...")
        await asyncio.sleep(5)
        
        # Show final stats
        response = await client.get(f"{base_url}/api/v1/products/")
        products = response.json()
        
        print("\n🏆 Финальные рейтинги:")
        for product in sorted(products, key=lambda x: x['average_rating'], reverse=True):
            print(f"  {product['name']}: {product['average_rating']:.1f}/5 ({product['reviews_count']} отзывов)")


if __name__ == "__main__":
    asyncio.run(create_realistic_reviews())
