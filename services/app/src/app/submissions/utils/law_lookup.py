import re

from strazh_contracts.laws import LAWS_DATABASE

_DATABASE = {k.lower(): v for k, v in LAWS_DATABASE.items()}


def find_law_link(law_name: str) -> str | None:
    law_lower = law_name.lower().strip()
    if law_lower in _DATABASE:
        return _DATABASE[law_lower]
    for key, url in _DATABASE.items():
        if key in law_lower or law_lower in key:
            return url
    numbers = re.findall(r"\d+", law_lower)
    for num in numbers:
        for pattern in (f"ст.{num}", f"ст {num}", num):
            if pattern in _DATABASE:
                return _DATABASE[pattern]
    return None
