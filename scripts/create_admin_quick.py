#!/usr/bin/env python3
"""Create admin user script with predefined credentials"""

import asyncio
import sys
import os

# Add the src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.db.session import async_session_maker
from src.services.auth_service import create_user, get_user_by_email
from src.schemas.user import UserCreate


async def create_admin():
    """Create admin user with predefined credentials"""
    email = "admin@example.com"
    password = "admin123"
    
    async with async_session_maker() as db:
        # Check if user already exists
        existing_user = await get_user_by_email(db, email)
        if existing_user:
            print(f"Admin user {email} already exists!")
            return
        
        # Create admin user
        admin_create = UserCreate(
            email=email,
            password=password,
            is_active=True,
            is_superuser=True
        )
        
        admin = await create_user(db, admin_create)
        print(f"✅ Admin user created: {admin.email}")
        print(f"   Login: {email}")
        print(f"   Password: {password}")


if __name__ == "__main__":
    asyncio.run(create_admin())
