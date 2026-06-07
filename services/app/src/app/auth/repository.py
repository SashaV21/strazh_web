from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload

from app.auth.models import Role, User
from app.auth.schemas import UserFilterParams
from app.core.pagination import PaginationParams
from app.core.repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def _default_options(self) -> list:
        return [selectinload(User.roles).joinedload(Role.permissions)]

    async def get_all_users(
        self, pagination: PaginationParams, filters: UserFilterParams
    ) -> tuple[list[User], int]:
        where_clauses = []
        if filters.is_active is not None:
            where_clauses.append(User.is_active == filters.is_active)
        if filters.username is not None:
            where_clauses.append(User.username.ilike(f"%{filters.username}%"))
        return await self.get_all(pagination, where_clauses)


class RoleRepository(BaseRepository[Role]):
    def _default_options(self) -> list:
        return [joinedload(Role.permissions)]

    async def get_by_name(self, name: str) -> Role | None:
        result = await self.session.execute(
            select(Role).where(Role.name == name)
        )
        return result.scalar_one_or_none()
