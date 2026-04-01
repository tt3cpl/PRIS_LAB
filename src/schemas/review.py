import uuid
from typing import Any

from pydantic import BaseModel, Field


class ReviewBase(BaseModel):
    text: str
    rating: int = Field(ge=1, le=5, description="Rating from 1 to 5")


class ReviewCreate(ReviewBase):
    product_id: uuid.UUID


class ReviewUpdate(BaseModel):
    text: str | None = None
    rating: int | None = Field(None, ge=1, le=5, description="Rating from 1 to 5")


class Review(ReviewBase):
    id: uuid.UUID
    product_id: uuid.UUID
    author_id: uuid.UUID
    sentiment: str | None
    image_url: str | None

    class Config:
        from_attributes = True
