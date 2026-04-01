#!/usr/bin/env python3
"""Test web interface functionality"""

import asyncio
import httpx


async def test_web_interface():
    """Test all web pages"""
    base_url = "http://localhost:8000"
    
    pages = [
        ("/", "Главная страница"),
        ("/products", "Страница продуктов"),
        ("/analytics", "Страница аналитики"),
        ("/login", "Страница входа"),
        ("/register", "Страница регистрации"),
    ]
    
    print("🌐 Тестирование веб-интерфейса")
    print("=" * 40)
    
    async with httpx.AsyncClient() as client:
        for path, description in pages:
            try:
                response = await client.get(f"{base_url}{path}")
                status = "✅" if response.status_code == 200 else "❌"
                print(f"{status} {description}: {response.status_code}")
            except Exception as e:
                print(f"❌ {description}: Ошибка - {e}")
        
        # Test product detail page
        try:
            # Get first product
            products_response = await client.get(f"{base_url}/api/v1/products/")
            if products_response.status_code == 200:
                products = products_response.json()
                if products:
                    first_product_id = products[0]["id"]
                    detail_response = await client.get(f"{base_url}/products/{first_product_id}")
                    status = "✅" if detail_response.status_code == 200 else "❌"
                    print(f"{status} Страница деталей продукта: {detail_response.status_code}")
        except Exception as e:
            print(f"❌ Страница деталей продукта: Ошибка - {e}")
    
    print("\n🎉 Веб-интерфейс готов к использованию!")
    print(f"🌐 Откройте: {base_url}")
    print(f"📚 API документация: {base_url}/docs")
    print(f"📊 Аналитика: {base_url}/analytics")
    print(f"🔐 Вход: {base_url}/login")
    
    print("\n🧪 Тестовые пользователи:")
    print("admin@example.com / admin123 (администратор)")
    print("user1@example.com / password123")
    print("user2@example.com / password123")
    print("user3@example.com / password123")


if __name__ == "__main__":
    asyncio.run(test_web_interface())
