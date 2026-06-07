"""Rule-based analysis when RAG/Ollama is unavailable."""

import re

from strazh_contracts.rag import AnalysisResult, LawReference, StructuredAnalysis

_DISCRIMINATION = re.compile(
    r"славян|русск|только\s+мужчин|без\s+детей|национальн",
    re.IGNORECASE,
)
_FALSE_DISCOUNT = re.compile(
    r"скидк[аи]?\s*(?:до\s*)?9[0-9]\s*%|100\s*%|бесплатно",
    re.IGNORECASE,
)


def fallback_analyze(text: str) -> StructuredAnalysis:
    lower = text.lower()
    if _DISCRIMINATION.search(text):
        return StructuredAnalysis(
            result=AnalysisResult.ILLEGAL,
            comment="Обнаружены признаки дискриминации по национальному или иным признакам.",
            laws=[LawReference(title="ст. 5 ФЗ «О рекламе»", url=None)],
            raw_answer="РЕЗУЛЬТАТ: незаконно\nКОММЕНТАРИЙ: Дискриминация в рекламе.\nЗАКОНЫ: ст. 5 ФЗ «О рекламе»",
        )
    if _FALSE_DISCOUNT.search(text):
        return StructuredAnalysis(
            result=AnalysisResult.CONSULTATION,
            comment="Заявлена крупная скидка — требуется проверка достоверности формулировок.",
            laws=[LawReference(title="ст. 5 ФЗ «О рекламе» (недостоверность)", url=None)],
            raw_answer="РЕЗУЛЬТАТ: требуется консультация\nКОММЕНТАРИЙ: Риск недостоверной рекламы.\nЗАКОНЫ: ст. 5 ФЗ «О рекламе»",
        )
    if len(text.strip()) < 40:
        return StructuredAnalysis(
            result=AnalysisResult.CONSULTATION,
            comment="Текст слишком короткий для полной автоматической оценки.",
            laws=[],
            raw_answer="РЕЗУЛЬТАТ: требуется консультация\nКОММЕНТАРИЙ: Неполный фрагмент.",
        )
    return StructuredAnalysis(
        result=AnalysisResult.LEGAL,
        comment="Явных нарушений не обнаружено (резервный анализ без LLM).",
        laws=[],
        raw_answer="РЕЗУЛЬТАТ: законно\nКОММЕНТАРИЙ: Резервный анализ.\nЗАКОНЫ: —",
    )
