import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LawItem(BaseModel):
    id: str
    title: str
    url: str
    category: str
    is_custom: bool = False


class LawCategory(BaseModel):
    name: str
    laws: list[LawItem]


class LawsCatalogResponse(BaseModel):
    categories: list[LawCategory]
    total: int


class PracticeItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    category: str
    summary: str
    url: str | None


class PracticeItemCreate(BaseModel):
    title: str = Field(min_length=1)
    category: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    url: str | None = None


class CustomLawCreate(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    url: str = Field(default="", max_length=512)
    category: str = Field(default="Прочее", max_length=64)
    external_id: str | None = Field(default=None, max_length=64)
