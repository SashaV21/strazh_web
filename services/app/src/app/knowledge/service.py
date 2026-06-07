import hashlib
import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.blog.models import SearchHistory
from app.core.exceptions import NotFoundError
from app.core.pagination import PaginationParams
from app.knowledge.models import CustomLaw, PracticeItem
from app.knowledge.schemas import (
    CustomLawCreate,
    LawItem,
    LawsCatalogResponse,
    PracticeItemCreate,
)
from app.knowledge.utils.laws_catalog import build_laws_catalog, get_law_by_id


class KnowledgeService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _custom_law_rows(self) -> list[dict]:
        result = await self.session.execute(
            select(CustomLaw).order_by(CustomLaw.category, CustomLaw.title)
        )
        rows = []
        for law in result.scalars().all():
            rows.append(
                {
                    "id": law.external_id,
                    "title": law.title,
                    "url": law.url,
                    "category": law.category,
                    "is_custom": True,
                }
            )
        return rows

    async def list_laws(
        self, q: str | None = None, category: str | None = None
    ) -> LawsCatalogResponse:
        catalog = build_laws_catalog(await self._custom_law_rows())
        if not q and not category:
            return catalog

        filtered = []
        q_lower = q.lower() if q else None
        for cat in catalog.categories:
            if category and cat.name.lower() != category.lower():
                continue
            laws = cat.laws
            if q_lower:
                laws = [
                    law
                    for law in laws
                    if q_lower in law.title.lower()
                    or q_lower in law.category.lower()
                ]
            if laws:
                filtered.append(cat.model_copy(update={"laws": laws}))
        total = sum(len(c.laws) for c in filtered)
        return LawsCatalogResponse(categories=filtered, total=total)

    async def get_law(self, law_id: str) -> LawItem | None:
        return get_law_by_id(law_id, await self._custom_law_rows())

    async def add_custom_law(self, data: CustomLawCreate) -> LawItem:
        external_id = data.external_id or hashlib.sha256(
            f"{data.title}:{data.url}".encode()
        ).hexdigest()[:12]
        law = CustomLaw(
            title=data.title,
            url=data.url or "",
            category=data.category,
            external_id=external_id,
        )
        self.session.add(law)
        await self.session.flush()
        return LawItem(
            id=law.external_id,
            title=law.title,
            url=law.url,
            category=law.category,
            is_custom=True,
        )

    async def delete_custom_law(self, law_id: str) -> None:
        result = await self.session.execute(
            select(CustomLaw).where(CustomLaw.external_id == law_id)
        )
        law = result.scalar_one_or_none()
        if not law:
            raise NotFoundError("Custom law not found")
        await self.session.delete(law)

    async def delete_practice(self, item_id: uuid.UUID) -> None:
        result = await self.session.execute(
            select(PracticeItem).where(PracticeItem.id == item_id)
        )
        item = result.scalar_one_or_none()
        if not item:
            raise NotFoundError("Practice item not found")
        await self.session.delete(item)

    async def list_practice(
        self,
        pagination: PaginationParams,
        q: str | None = None,
        category: str | None = None,
    ) -> tuple[list[PracticeItem], int]:
        stmt = select(PracticeItem)
        count_stmt = select(PracticeItem.id)
        if category:
            stmt = stmt.where(PracticeItem.category.ilike(category))
            count_stmt = count_stmt.where(PracticeItem.category.ilike(category))
        if q:
            pattern = f"%{q}%"
            cond = or_(
                PracticeItem.title.ilike(pattern),
                PracticeItem.summary.ilike(pattern),
            )
            stmt = stmt.where(cond)
            count_stmt = count_stmt.where(cond)
        total = len((await self.session.execute(count_stmt)).all())
        stmt = (
            stmt.order_by(PracticeItem.created_at.desc())
            .offset(pagination.offset)
            .limit(pagination.limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all()), total

    async def upsert_practice(self, data: PracticeItemCreate) -> PracticeItem:
        item = PracticeItem(
            title=data.title,
            category=data.category,
            summary=data.summary,
            url=data.url,
        )
        self.session.add(item)
        await self.session.flush()
        return item

    async def record_search(self, user_id: uuid.UUID, query: str) -> None:
        self.session.add(
            SearchHistory(user_id=user_id, context="knowledge", query=query.strip()[:512])
        )
        await self.session.flush()

    async def search_history(self, user_id: uuid.UUID, limit: int = 20) -> list[str]:
        result = await self.session.execute(
            select(SearchHistory.query)
            .where(
                SearchHistory.user_id == user_id,
                SearchHistory.context == "knowledge",
            )
            .order_by(SearchHistory.created_at.desc())
            .limit(limit)
        )
        seen: set[str] = set()
        out: list[str] = []
        for row in result.scalars().all():
            if row not in seen:
                seen.add(row)
                out.append(row)
        return out
