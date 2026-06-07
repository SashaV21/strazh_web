import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BlogPostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    slug: str
    body: str
    published: bool
    created_at: datetime


class BlogPostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    slug: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1)
    published: bool = True


class BlogPostUpdate(BaseModel):
    title: str | None = None
    body: str | None = None
    published: bool | None = None
