from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class AnalysisResult(StrEnum):
    LEGAL = "legal"
    ILLEGAL = "illegal"
    CONSULTATION = "consultation"
    UNKNOWN = "unknown"


class LawReference(BaseModel):
    title: str
    url: str | None = None


class StructuredAnalysis(BaseModel):
    result: AnalysisResult
    comment: str
    laws: list[LawReference] = Field(default_factory=list)
    raw_answer: str


class AnalyzeRequest(BaseModel):
    question: str = Field(min_length=1, max_length=50_000)


class LawSource(BaseModel):
    page_content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnalyzeResponse(BaseModel):
    answer: str
    structured: StructuredAnalysis | None = None
    sources: list[LawSource] = Field(default_factory=list)
    laws_found: list[str] = Field(default_factory=list)
