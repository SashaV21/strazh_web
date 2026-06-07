import re

from strazh_contracts.fragment import FragmentClass, ReportTier
from strazh_contracts.rag import AnalysisResult


_INCOMPLETE_MARKERS = re.compile(
    r"(?:\.\.\.|…|обрыв|неполн|незаверш|продолжите|дополните)",
    re.IGNORECASE,
)


def is_incomplete_text(text: str) -> bool:
    stripped = text.strip()
    if len(stripped) < 30:
        return True
    if _INCOMPLETE_MARKERS.search(stripped):
        return True
    if stripped.endswith(("...", "…", ",")):
        return True
    return False


def map_to_fragment_class(
    result: AnalysisResult,
    raw_content: str | None = None,
    grammar_ok: bool = True,
) -> FragmentClass | None:
    if result == AnalysisResult.ILLEGAL:
        return FragmentClass.BAD
    if result in (AnalysisResult.CONSULTATION, AnalysisResult.UNKNOWN):
        return FragmentClass.NEEDS_EXPLANATION
    if result == AnalysisResult.LEGAL:
        if raw_content and is_incomplete_text(raw_content):
            return FragmentClass.UNFINISHED
        return None
    return FragmentClass.NEEDS_EXPLANATION


def derive_task_name(result: AnalysisResult, fragment_class: FragmentClass) -> str:
    if fragment_class == FragmentClass.BAD:
        return "Исправить нарушения в фрагменте"
    if fragment_class == FragmentClass.UNFINISHED:
        return "Дополнить текст фрагмента"
    if result == AnalysisResult.CONSULTATION:
        return "Запросить юридическую консультацию"
    return "Уточнить формулировки"


def derive_fragment_description(comment: str, fragment_class: FragmentClass) -> str | None:
    if fragment_class != FragmentClass.UNFINISHED:
        return None
    return comment[:500] if comment else "Текст фрагмента неполный или требует доработки"


def resolve_report_tier(
    role_names: set[str],
    plan: str,
) -> ReportTier:
    if "lawyer" in role_names or "admin" in role_names or "expert" in role_names:
        return ReportTier.EXTENDED
    if plan in ("basic", "pro"):
        return ReportTier.EXTENDED
    return ReportTier.BRIEF
