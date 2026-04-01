#!/usr/bin/env python3
"""Generate realistic data for Review Analytics MVP"""

import asyncio
import httpx
import random
from datetime import datetime, timedelta
import uuid


class RealisticDataGenerator:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.users = []
        self.products = []
        self.reviews = []
        
    def generate_users(self):
        """Generate realistic users"""
        user_data = [
            {"email": "alex.petrov@example.com", "password": "password123"},
            {"email": "maria.ivanova@example.com", "password": "password123"},
            {"email": "dmitry.sokolov@example.com", "password": "password123"},
            {"email": "elena.kuznetsova@example.com", "password": "password123"},
            {"email": "sergey.mikhailov@example.com", "password": "password123"},
            {"email": "anna.belogolova@example.com", "password": "password123"},
            {"email": "pavel.vorobev@example.com", "password": "password123"},
            {"email": "olga.novikova@example.com", "password": "password123"},
        ]
        return user_data
    
    def generate_products(self):
        """Generate realistic products"""
        return [
            {
                "name": "iPhone 15 Pro Max",
                "description": "Флагманский смартфон Apple с титановым корпусом, 5-кратным зумом и процессором A17 Pro. Идеален для профессиональной фотографии и видео."
            },
            {
                "name": "MacBook Pro 16\" M3 Max",
                "description": "Мощнейший ноутбук Apple с 32-ядерным процессором M3 Max, 96 ГБ unified memory и дисплеем Liquid Retina XDR. Для профессионалов."
            },
            {
                "name": "AirPods Pro 2",
                "description": "Беспроводные наушники с активным шумоподавлением 2-го поколения, адаптивным звуком и до 6 часов работы."
            },
            {
                "name": "iPad Pro 12.9\" M2",
                "description": "Профессиональный планшет с дисплеем Liquid Retina XDR, поддержкой Apple Pencil 2 и процессором M2. Для творчества и работы."
            },
            {
                "name": "Apple Watch Ultra 2",
                "description": "Премиальные умные часы с титановым корпусом, 100-метровой водонепроницаемостью и до 36 часов работы."
            },
            {
                "name": "Mac Studio M2 Ultra",
                "description": "Компактная рабочая станция с 24-ядерным процессором M2 Ultra, 76 ГБ unified memory и до 22 ТБ хранилища."
            },
            {
                "name": "HomePod 2",
                "description": "Умная колонка с пространственным аудио, Siri и поддержкой Matter. Для умного дома."
            },
            {
                "name": "Apple TV 4K",
                "description": "Медиаплеер 4K с процессором A15 Bionic, поддержкой HDR10+ и Dolby Vision. Для кинотеатра дома."
            }
        ]
    
    def generate_review_texts(self):
        """Generate realistic review texts with different sentiments"""
        positive_reviews = [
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
        ]
        
        negative_reviews = [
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
        ]
        
        neutral_reviews = [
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
        
        return {
            "positive": positive_reviews,
            "negative": negative_reviews,
            "neutral": neutral_reviews
        }
    
    async def create_users(self):
        """Create users"""
        print("👥 Создание пользователей...")
        async with httpx.AsyncClient() as client:
            for user_data in self.generate_users():
                try:
                    response = await client.post(
                        f"{self.base_url}/api/v1/auth/register",
                        json=user_data
                    )
                    if response.status_code == 200:
                        print(f"✅ Создан пользователь: {user_data['email']}")
                        self.users.append(user_data)
                    elif "already exists" in response.text:
                        print(f"ℹ️ Пользователь уже существует: {user_data['email']}")
                        self.users.append(user_data)
                except Exception as e:
                    print(f"❌ Ошибка создания пользователя: {e}")
    
    async def login_users(self):
        """Login all users and get tokens"""
        print("🔐 Вход пользователей...")
        async with httpx.AsyncClient() as client:
            for user in self.users:
                try:
                    response = await client.post(
                        f"{self.base_url}/api/v1/auth/login",
                        data={"username": user["email"], "password": user["password"]}
                    )
                    if response.status_code == 200:
                        data = response.json()
                        user["token"] = data["access_token"]
                        print(f"✅ Вход выполнен: {user['email']}")
                except Exception as e:
                    print(f"❌ Ошибка входа: {e}")
    
    async def create_products(self):
        """Create products"""
        print("📱 Создание продуктов...")
        async with httpx.AsyncClient() as client:
            admin_token = None
            # Find admin user
            for user in self.users:
                if "admin" in user["email"]:
                    admin_token = user.get("token")
                    break
            
            if not admin_token:
                # Use first user as admin
                admin_token = self.users[0].get("token")
            
            for product_data in self.generate_products():
                try:
                    response = await client.post(
                        f"{self.base_url}/api/v1/products/",
                        json=product_data,
                        headers={"Authorization": f"Bearer {admin_token}"}
                    )
                    if response.status_code == 200:
                        product = response.json()
                        self.products.append(product)
                        print(f"✅ Создан продукт: {product['name']}")
                except Exception as e:
                    print(f"❌ Ошибка создания продукта: {e}")
    
    async def create_reviews(self):
        """Create realistic reviews"""
        print("📝 Создание отзывов...")
        review_texts = self.generate_review_texts()
        
        async with httpx.AsyncClient() as client:
            for product in self.products:
                # Create 3-8 reviews per product
                num_reviews = random.randint(3, 8)
                
                for i in range(num_reviews):
                    user = random.choice(self.users)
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
                    
                    try:
                        response = await client.post(
                            f"{self.base_url}/api/v1/reviews/",
                            json={
                                "product_id": product["id"],
                                "text": text,
                                "rating": rating
                            },
                            headers={"Authorization": f"Bearer {user['token']}"}
                        )
                        if response.status_code == 200:
                            review = response.json()
                            self.reviews.append(review)
                            print(f"✅ Создан отзыв: {product['name']} - {rating}/5 ({sentiment})")
                        else:
                            print(f"❌ Ошибка создания отзыва: {response.text}")
                    except Exception as e:
                        print(f"❌ Ошибка создания отзыва: {e}")
    
    async def wait_for_sentiment_analysis(self):
        """Wait for sentiment analysis to complete"""
        print("⏳ Ожидание анализа тональности...")
        await asyncio.sleep(8)
    
    async def show_statistics(self):
        """Show generation statistics"""
        print("\n📊 Статистика сгенерированных данных:")
        print(f"👥 Пользователей: {len(self.users)}")
        print(f"📱 Продуктов: {len(self.products)}")
        print(f"📝 Отзывов: {len(self.reviews)}")
        
        # Show product ratings
        print("\n🏆 Рейтинг продуктов:")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/api/v1/products/")
            if response.status_code == 200:
                products = response.json()
                for product in sorted(products, key=lambda x: x['average_rating'], reverse=True):
                    print(f"  {product['name']}: {product['average_rating']:.1f}/5 ({product['reviews_count']} отзывов)")
    
    async def generate_all(self):
        """Generate all realistic data"""
        print("🚀 Генерация реалистичных данных для Review Analytics")
        print("=" * 60)
        
        await self.create_users()
        await self.login_users()
        await self.create_products()
        await self.create_reviews()
        await self.wait_for_sentiment_analysis()
        await self.show_statistics()
        
        print("\n" + "=" * 60)
        print("🎉 Данные успешно сгенерированы!")
        print(f"🌐 Откройте: {self.base_url}")
        print(f"📊 Аналитика: {self.base_url}/analytics")
        print(f"📚 API: {self.base_url}/docs")


if __name__ == "__main__":
    generator = RealisticDataGenerator()
    asyncio.run(generator.generate_all())
