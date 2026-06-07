import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StatisticsSummary(BaseModel):
    total_checks: int
    by_fragment_class: dict[str, int]
    by_ai_result: dict[str, int]
    pending_review: int


class ReportCreate(BaseModel):
    title: str = Field(default="Отчёт по проверкам", max_length=255)


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    body: str
    data: dict[str, Any] | None
    created_at: datetime
