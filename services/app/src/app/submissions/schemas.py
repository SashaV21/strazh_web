import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from strazh_contracts.common import AnalysisStatus
from strazh_contracts.fragment import FragmentClass, ReportTier
from strazh_contracts.rag import AnalysisResult, LawReference, StructuredAnalysis


class SubmissionCreateText(BaseModel):
    text: str = Field(min_length=1, max_length=50_000)


class SubmissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    content_type: str
    raw_content: str | None
    analysis_status: AnalysisStatus
    suspicious: bool
    reviewed_by_expert: bool
    ai_response: str | None
    final_response: str | None
    ai_confidence: float | None
    ai_result: AnalysisResult | None = None
    ai_comment: str | None = None
    ai_laws: list[LawReference] | None = None
    structured_analysis: StructuredAnalysis | None = None
    fragment_class: FragmentClass | None = None
    task_name: str | None = None
    fragment_description: str | None = None
    grammar_ok: bool | None = None
    grammar_issues: list[str] | None = None
    report_tier: ReportTier | None = None
    created_at: datetime
    updated_at: datetime | None

    @model_validator(mode="after")
    def build_structured_analysis(self) -> "SubmissionRead":
        if self.structured_analysis is not None:
            return self

        if self.ai_result or self.ai_comment or self.ai_laws:
            self.structured_analysis = StructuredAnalysis(
                result=self.ai_result or AnalysisResult.UNKNOWN,
                comment=self.ai_comment or "",
                laws=self.ai_laws or [],
                raw_answer=self.ai_response or "",
            )
        return self


class SubmissionReviewUpdate(BaseModel):
    final_response: str = Field(min_length=1)
    suspicious: bool | None = None
    template_data: dict[str, Any] | None = None
