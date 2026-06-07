import re

from strazh_contracts.rag import AnalysisResult, LawReference, StructuredAnalysis

CONFIDENCE_MAP: dict[AnalysisResult, float] = {
    AnalysisResult.LEGAL: 0.85,
    AnalysisResult.ILLEGAL: 0.85,
    AnalysisResult.CONSULTATION: 0.0,
    AnalysisResult.UNKNOWN: 0.0,
}

_LAW_MENTION_RE = re.compile(
    r"(?:ст\.?\s*\d+(?:\.\d+)?(?:\s*(?:УК|КоАП|ГК|ФЗ)(?:\s*РФ)?(?:\s*о\s*рекламе)?)?"
    r"|статья\s+\d+(?:\.\d+)?[^|,\n()]*)",
    re.IGNORECASE,
)


def parse_result_class(answer: str) -> AnalysisResult:
    match = re.search(r"РЕЗУЛЬТАТ:\s*(.+)", answer, re.IGNORECASE)
    if not match:
        return AnalysisResult.UNKNOWN

    result_class = match.group(1).strip().lower()
    if "требуется консультация" in result_class:
        return AnalysisResult.CONSULTATION
    if "незаконно" in result_class:
        return AnalysisResult.ILLEGAL
    if "законно" in result_class:
        return AnalysisResult.LEGAL
    return AnalysisResult.UNKNOWN


def sanitize_comment(comment: str) -> str:
    text = comment.strip()
    text = re.sub(r"\s*ФОРМА[ТЛ][A-ZА-Яa-zа-я]*:?\s*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*ШАБЛОН[^.]*:?\s*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*КОНТЕКСТ:.*$", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"\s*(?:ЗАКОНЫ|ZAKONY):.*$", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"\s*РЕЗУЛЬТАТ:.*$", "", text, flags=re.DOTALL | re.IGNORECASE)
    return text.strip(" .,:;")


def extract_comment(answer: str) -> str:
    match = re.search(
        r"КОММЕНТАРИЙ:\s*(.+?)(?:\n\s*(?:ЗАКОНЫ|ZAKONY):|$)",
        answer,
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        return ""
    return sanitize_comment(match.group(1))


def extract_law_names(answer: str) -> list[str]:
    match = re.search(r"(?:ЗАКОНЫ|ZAKONY):\s*([^\n]+)", answer, re.IGNORECASE)
    if match:
        names = [law.strip() for law in match.group(1).split("|") if law.strip()]
        if names and names[0].lower() not in {"нет", "—", "-", "нет нарушений"}:
            return names

    return infer_law_mentions(answer)


def infer_law_mentions(text: str) -> list[str]:
    seen: set[str] = set()
    laws: list[str] = []
    for match in _LAW_MENTION_RE.finditer(text):
        name = re.sub(r"\s+", " ", match.group(0)).strip(" .,;()")
        key = name.lower()
        if key not in seen:
            seen.add(key)
            laws.append(name)
    return laws


def resolve_law_references(
    law_names: list[str],
    find_link,
) -> list[LawReference]:
    references: list[LawReference] = []
    seen_urls: set[str] = set()

    for name in law_names:
        url = find_link(name) if find_link else None
        if url and url in seen_urls:
            continue
        if url:
            seen_urls.add(url)
        references.append(LawReference(title=name, url=url))

    return references


def parse_structured_answer(
    answer: str,
    laws_found: list[str] | None = None,
    find_link=None,
) -> StructuredAnalysis:
    result = parse_result_class(answer)
    comment = extract_comment(answer)
    law_names = laws_found or extract_law_names(answer)
    if not law_names and comment:
        law_names = infer_law_mentions(comment)
    laws = resolve_law_references(law_names, find_link)

    return StructuredAnalysis(
        result=result,
        comment=comment,
        laws=laws,
        raw_answer=answer,
    )


def classify_ai_response(answer: str) -> tuple[float, bool]:
    result = parse_result_class(answer)
    confidence = CONFIDENCE_MAP[result]
    suspicious = result in (AnalysisResult.CONSULTATION, AnalysisResult.UNKNOWN)
    return confidence, suspicious
