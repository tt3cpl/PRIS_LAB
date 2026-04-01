import uuid
from typing import Any

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    is_active: bool = True
    is_superuser: bool = False


class UserCreate(UserBase):
    password: str


class UserInDB(UserBase):
    id: uuid.UUID
    hashed_password: str

    class Config:
        from_attributes = True


class User(UserBase):
    id: uuid.UUID

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = None
    is_active: bool | None = None
