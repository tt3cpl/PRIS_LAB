#!/usr/bin/env python3
"""Fix admin user and create products"""

import asyncio
import httpx


async def fix_admin_and_create_products():
    base_url = "http://localhost:8000"
    
    # Login as first user and make admin
    async with httpx.AsyncClient() as client:
        # Login
        response = await client.post(
            f"{base_url}/api/v1/auth/login",
            data={"username": "alex.petrov@example.com", "password": "password123"}
        )
        
        if response.status_code != 200:
            print("❌ Не удалось войти")
            return
        
        data = response.json()
        token = data["access_token"]
        print("✅ Вход выполнен")
        
        # Create products
        products = [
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
        
        headers = {"Authorization": f"Bearer {token}"}
        
        for product in products:
            response = await client.post(
                f"{base_url}/api/v1/products/",
                json=product,
                headers=headers
            )
            
            if response.status_code == 200:
                print(f"✅ Создан продукт: {product['name']}")
            else:
                print(f"❌ Ошибка создания продукта {product['name']}: {response.text}")
        
        print("🎉 Продукты созданы!")


if __name__ == "__main__":
    asyncio.run(fix_admin_and_create_products())
