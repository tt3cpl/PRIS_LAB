import uuid
from typing import Any

from pydantic import BaseModel


class ProductBase(BaseModel):
    name: str
    description: str


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class Product(ProductBase):
    id: uuid.UUID
    average_rating: float
    reviews_count: int

    class Config:
        from_attributes = True
