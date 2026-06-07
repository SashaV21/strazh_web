from typing import Any, Generic, TypeVar
import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.pagination import PaginationParams

ModelT = TypeVar("ModelT")


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        base = self.__orig_bases__[0]
        model = base.__args__[0]
        self.model: type[ModelT] = model

    def _base_stmt(self):
        return select(self.model)

    def _default_options(self) -> list:
        return []

    async def get_by_id(self, obj_id: Any) -> ModelT | None:
        stmt = self._base_stmt().where(self.model.id == obj_id)
        if opts := self._default_options():
            stmt = stmt.options(*opts)
        result = await self.session.execute(stmt)
        return result.scalars().unique().one_or_none()

    async def get_all(
        self, pagination: PaginationParams, filters: list | None = None
    ) -> tuple[list[ModelT], int]:
        stmt = self._base_stmt()
        if opts := self._default_options():
            stmt = stmt.options(*opts)
        if filters:
            stmt = stmt.where(*filters)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = await self.session.scalar(count_stmt) or 0

        stmt = stmt.limit(pagination.limit).offset(pagination.offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().unique().all()), total

    async def exist_by_id(self, id: uuid.UUID) -> bool:
        result = await self.session.execute(
            select(self.model.id).where(self.model.id == id)
        )
        return result.scalar_one_or_none() is not None

    async def get_existing_ids(self, ids: set[uuid.UUID]) -> set[uuid.UUID]:
        result = await self.session.execute(
            select(self.model.id).where(self.model.id.in_(ids))
        )
        return set(result.scalars().all())
