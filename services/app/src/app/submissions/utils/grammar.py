import re

_GRAMMAR_PATTERNS = [
    (re.compile(r"\s{2,}"), "Лишние пробелы"),
    (re.compile(r"[.!?]{3,}"), "Повтор знаков препинания"),
    (re.compile(r"\b(?:реклама|объявление)\b", re.I), None),
]


def check_grammar(text: str) -> tuple[bool, list[str]]:
    issues: list[str] = []
    stripped = text.strip()
    if len(stripped) < 10:
        issues.append("Слишком короткий текст")
    for pattern, message in _GRAMMAR_PATTERNS:
        if message and pattern.search(stripped):
            issues.append(message)
    if not stripped[0].isupper() and stripped[0].isalpha():
        issues.append("Текст должен начинаться с заглавной буквы")
    return len(issues) == 0, issues
