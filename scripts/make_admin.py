#!/usr/bin/env python3
"""Make user admin directly in database"""

import asyncio
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.db.session import async_session_maker


async def make_user_admin():
    """Make first user admin"""
    async with async_session_maker() as db:
        from sqlalchemy import text
        
        # Make first user admin
        result = await db.execute(
            text("UPDATE users SET is_superuser = true WHERE email = 'alex.petrov@example.com'")
        )
        await db.commit()
        
        print("✅ Пользователь alex.petrov@example.com сделан администратором")
        
        # Check admin status
        result = await db.execute(
            text("SELECT email, is_superuser FROM users LIMIT 5")
        )
        users = result.fetchall()
        
        print("\n📋 Пользователи:")
        for user in users:
            status = "ADMIN" if user.is_superuser else "USER"
            print(f"  {user.email} - {status}")


if __name__ == "__main__":
    asyncio.run(make_user_admin())
