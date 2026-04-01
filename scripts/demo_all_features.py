#!/usr/bin/env python3
"""Complete demo of all Review Analytics features"""

import asyncio
import httpx


async def demo_all_features():
    base_url = "http://localhost:8000"
    
    print("🚀 ПОЛНАЯ ДЕМОНСТРАЦИЯ REVIEW ANALYTICS")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        # 1. Login as admin
        print("\n🔐 1. Вход как администратор...")
        response = await client.post(
            f"{base_url}/api/v1/auth/login",
            data={"username": "alex.petrov@example.com", "password": "password123"}
        )
        
        if response.status_code != 200:
            print("❌ Не удалось войти как администратор")
            return
        
        data = response.json()
        admin_token = data["access_token"]
        headers = {"Authorization": f"Bearer {admin_token}"}
        print("✅ Вход выполнен успешно")
        
        # 2. Create new product
        print("\n📱 2. Создание нового продукта...")
        new_product = {
            "name": "Samsung Galaxy S24 Ultra",
            "description": "Флагманский смартфон Samsung с камерой 200 Мпикс, S Pen и процессором Snapdragon 8 Gen 3."
        }
        
        response = await client.post(
            f"{base_url}/api/v1/products/",
            json=new_product,
            headers=headers
        )
        
        if response.status_code == 200:
            product = response.json()
            print(f"✅ Продукт создан: {product['name']}")
        else:
            print(f"❌ Ошибка создания продукта: {response.text}")
            return
        
        # 3. Edit product
        print("\n✏️ 3. Редактирование продукта...")
        updated_product = {
            "name": "Samsung Galaxy S24 Ultra (Updated)",
            "description": "Обновленное описание: Флагманский смартфон с улучшенной камерой и процессором."
        }
        
        response = await client.put(
            f"{base_url}/api/v1/products/{product['id']}",
            json=updated_product,
            headers=headers
        )
        
        if response.status_code == 200:
            print("✅ Продукт обновлен успешно")
        else:
            print(f"❌ Ошибка обновления продукта: {response.text}")
        
        # 4. Get all products
        print("\n📋 4. Получение всех продуктов...")
        response = await client.get(f"{base_url}/api/v1/products/")
        
        if response.status_code == 200:
            products = response.json()
            print(f"✅ Найдено продуктов: {len(products)}")
            
            # Show top 5 products
            top_products = sorted(products, key=lambda x: x['average_rating'], reverse=True)[:5]
            print("\n🏆 Топ 5 продуктов:")
            for i, product in enumerate(top_products, 1):
                print(f"  {i}. {product['name']} - {product['average_rating']:.1f}/5 ({product['reviews_count']} отзывов)")
        else:
            print("❌ Ошибка получения продуктов")
        
        # 5. Login as regular user
        print("\n👤 5. Вход как обычный пользователь...")
        response = await client.post(
            f"{base_url}/api/v1/auth/login",
            data={"username": "maria.ivanova@example.com", "password": "password123"}
        )
        
        if response.status_code != 200:
            print("❌ Не удалось войти как пользователь")
            return
        
        data = response.json()
        user_token = data["access_token"]
        user_headers = {"Authorization": f"Bearer {user_token}"}
        print("✅ Вход выполнен успешно")
        
        # 6. Create review
        print("\n📝 6. Создание отзыва...")
        if products:
            review_data = {
                "product_id": products[0]["id"],  # Use first product
                "text": "Просто замечательный смартфон! Камера снимает великолепно, батарея держит долго. Очень доволен покупкой, рекомендую всем друзьям!",
                "rating": 5
            }
            
            response = await client.post(
                f"{base_url}/api/v1/reviews/",
                json=review_data,
                headers=user_headers
            )
            
            if response.status_code == 200:
                review = response.json()
                print(f"✅ Отзыв создан: {review['text'][:50]}...")
            else:
                print(f"❌ Ошибка создания отзыва: {response.text}")
        
        # 7. Get analytics
        print("\n📊 7. Получение аналитики...")
        response = await client.get(f"{base_url}/api/v1/analytics/overview")
        
        if response.status_code == 200:
            analytics = response.json()
            overview = analytics["overview"]
            print(f"✅ Аналитика получена:")
            print(f"   Всего продуктов: {overview['total_products']}")
            print(f"   Всего отзывов: {overview['total_reviews']}")
            print(f"   Средний рейтинг: {overview['average_rating']:.2f}")
            print(f"   Отзывов за 7 дней: {overview['recent_reviews_7_days']}")
            
            print("\n🏆 Топ продукты:")
            for i, product in enumerate(analytics["top_products"][:3], 1):
                print(f"   {i}. {product['name']} - {product['average_rating']:.1f}/5")
        else:
            print("❌ Ошибка получения аналитики")
        
        # 8. Test change password
        print("\n🔑 8. Тест изменения пароля...")
        password_data = {
            "currentPassword": "password123",
            "newPassword": "newpassword123"
        }
        
        response = await client.post(
            f"{base_url}/api/v1/auth/change-password",
            json=password_data,
            headers=user_headers
        )
        
        if response.status_code == 200:
            print("✅ Пароль изменен успешно")
        else:
            print(f"❌ Ошибка изменения пароля: {response.text}")
        
        print("\n" + "=" * 60)
        print("🎉 ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА!")
        print("\n🌐 Веб-интерфейс доступен по адресу:")
        print(f"   {base_url}")
        print("\n📋 Основные возможности:")
        print("   ✅ Создание/редактирование/удаление продуктов (админ)")
        print("   ✅ Создание/просмотр отзывов")
        print("   ✅ Автоматический расчет рейтингов")
        print("   ✅ Анализ тональности отзывов")
        print("   ✅ Детальная аналитика")
        print("   ✅ Управление профилем и паролем")
        print("   ✅ Адаптивный веб-интерфейс")
        
        print("\n🧪 Данные для входа:")
        print("   Администратор: alex.petrov@example.com / password123")
        print("   Пользователь: maria.ivanova@example.com / password123")
        print("   (пароль может быть изменен на 'newpassword123')")


if __name__ == "__main__":
    asyncio.run(demo_all_features())
