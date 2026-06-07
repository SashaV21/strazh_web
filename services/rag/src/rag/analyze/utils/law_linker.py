import re

from strazh_contracts.laws import LAWS_DATABASE
from strazh_contracts.rag import LawReference


class LawLinker:
    def __init__(self) -> None:
        self.database = {k.lower(): v for k, v in LAWS_DATABASE.items()}

    def find_link(self, law_name: str) -> str | None:
        law_lower = law_name.lower().strip()
        if law_lower in self.database:
            return self.database[law_lower]
        for key, url in self.database.items():
            if key in law_lower or law_lower in key:
                return url
        numbers = re.findall(r"\d+", law_lower)
        for num in numbers:
            for pattern in (f"ст.{num}", f"ст {num}", num):
                if pattern in self.database:
                    return self.database[pattern]
        return None

    def extract_laws(self, answer: str) -> list[str]:
        match = re.search(r"(?:ЗАКОНЫ|ZAKONY):\s*([^\n]+)", answer, re.IGNORECASE)
        if not match:
            return []
        return [law.strip() for law in match.group(1).split("|") if law.strip()]

    def resolve_references(self, laws: list[str]) -> list[LawReference]:
        references: list[LawReference] = []
        seen_urls: set[str] = set()

        for law in laws:
            link = self.find_link(law)
            if link and link in seen_urls:
                continue
            if link:
                seen_urls.add(link)
            references.append(LawReference(title=law, url=link))

        return references
