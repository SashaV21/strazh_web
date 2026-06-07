import hashlib

from strazh_contracts.laws import LAWS_DATABASE

from app.knowledge.schemas import LawCategory, LawItem, LawsCatalogResponse


def categorize_law(title: str, url: str) -> str:
    title_lower = title.lower()
    if "конституц" in title_lower or "28399" in url:
        return "Конституция"
    if "ук рф" in title_lower or "10699" in url:
        return "УК"
    if "коап" in title_lower or "34661" in url:
        return "КоАП"
    if "гк рф" in title_lower or "64629" in url or "5142" in url:
        return "ГК"
    if "58968" in url or "реклам" in title_lower or "фз-38" in title_lower:
        return "ФЗ-38"
    return "Прочее"


def slugify(title: str, url: str) -> str:
    digest = hashlib.sha256(f"{title}:{url}".encode()).hexdigest()[:12]
    return digest


def build_law_items(extra: list[dict] | None = None) -> list[LawItem]:
    by_url: dict[str, LawItem] = {}

    for title, url in LAWS_DATABASE.items():
        existing = by_url.get(url)
        if existing is None or len(title) > len(existing.title):
            by_url[url] = LawItem(
                id=slugify(title, url),
                title=title,
                url=url,
                category=categorize_law(title, url),
            )

    for row in extra or []:
        item = LawItem(
            id=row["id"],
            title=row["title"],
            url=row.get("url") or "",
            category=row.get("category") or "Прочее",
            is_custom=bool(row.get("is_custom")),
        )
        by_url[item.url or item.id] = item

    return sorted(by_url.values(), key=lambda item: (item.category, item.title))


def build_laws_catalog(extra: list[dict] | None = None) -> LawsCatalogResponse:
    items = build_law_items(extra)
    grouped: dict[str, list[LawItem]] = {}
    for law in items:
        grouped.setdefault(law.category, []).append(law)

    categories = [
        LawCategory(name=name, laws=laws)
        for name, laws in sorted(grouped.items(), key=lambda x: x[0])
    ]
    return LawsCatalogResponse(categories=categories, total=len(items))


def get_law_by_id(law_id: str, extra: list[dict] | None = None) -> LawItem | None:
    for law in build_law_items(extra):
        if law.id == law_id:
            return law
    return None
