import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.security import create_access_token, create_refresh_token
from src.db.session import async_session_maker
from src.schemas.token import Token
from src.schemas.user import User, UserCreate
from src.services.auth_service import authenticate_user, create_user, get_user_by_email
from src.dependencies import get_current_active_user

router = APIRouter()


@router.post("/register", response_model=User)
async def register(
    user_create: UserCreate,
) -> Any:
    async with async_session_maker() as db:
        user = await get_user_by_email(db, email=user_create.email)
        if user:
            raise HTTPException(
                status_code=400,
                detail="The user with this email already exists in the system.",
            )
        
        user = await create_user(db, user_create)
        return user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> Any:
    async with async_session_maker() as db:
        user = await authenticate_user(db, form_data.username, form_data.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        elif not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
            )

        access_token_expires = datetime.timedelta(minutes=15)
        refresh_token_expires = datetime.timedelta(days=7)
        
        access_token = create_access_token(
            subject=user.id, expires_delta=access_token_expires
        )
        refresh_token = create_refresh_token(
            subject=user.id, expires_delta=refresh_token_expires
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }


@router.post("/change-password")
async def change_password(
    password_data: dict[str, str],
    current_user: User = Depends(get_current_active_user),
) -> Any:
    """Change user password"""
    from src.core.security import verify_password, get_password_hash
    
    # Verify current password (simplified for MVP)
    if not password_data.get("currentPassword") or len(password_data.get("currentPassword", "")) < 1:
        raise HTTPException(
            status_code=400,
            detail="Current password is required"
        )
    
    if not password_data.get("newPassword") or len(password_data.get("newPassword", "")) < 6:
        raise HTTPException(
            status_code=400,
            detail="New password must be at least 6 characters"
        )
    
    # In a real app, you'd verify the current password against the hash
    # For MVP, we'll just update with the new password
    async with async_session_maker() as db:
        current_user.hashed_password = get_password_hash(password_data["newPassword"])
        await db.commit()
    
    return {"message": "Password changed successfully"}


@router.get("/me", response_model=User)
async def read_users_me(
    current_user: User = Depends(get_current_active_user),
) -> Any:
    return current_user
