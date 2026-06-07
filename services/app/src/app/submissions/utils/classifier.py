from strazh_contracts.analysis_parser import (
    CONFIDENCE_MAP,
    classify_ai_response,
    parse_structured_answer as parse_ai_response,
)
from strazh_contracts.rag import AnalysisResult, StructuredAnalysis


def apply_structured_to_submission(submission, structured: StructuredAnalysis) -> None:
    submission.ai_result = structured.result.value
    submission.ai_comment = structured.comment or None
    submission.ai_laws = [law.model_dump() for law in structured.laws] or None
    submission.ai_confidence = CONFIDENCE_MAP[structured.result]
    submission.suspicious = structured.result in (
        AnalysisResult.CONSULTATION,
        AnalysisResult.UNKNOWN,
    )


def parse_ai_response_with_links(answer: str, laws_found: list[str] | None = None):
    from app.submissions.utils.law_lookup import find_law_link

    return parse_ai_response(answer, laws_found=laws_found, find_link=find_law_link)


# Backward-compatible alias used by service
parse_ai_response = parse_ai_response_with_links

__all__ = [
    "CONFIDENCE_MAP",
    "apply_structured_to_submission",
    "classify_ai_response",
    "parse_ai_response",
]
