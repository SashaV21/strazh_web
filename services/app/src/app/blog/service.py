import re
import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.blog.models import BlogPost, SearchHistory
from app.blog.schemas import BlogPostCreate, BlogPostUpdate
from app.core.exceptions import NotFoundError
from app.core.pagination import PaginationParams


class BlogService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_posts(
        self, pagination: PaginationParams, q: str | None = None, published_only: bool = True
    ) -> tuple[list[BlogPost], int]:
        filters = []
        if published_only:
            filters.append(BlogPost.published.is_(True))
        if q:
            pattern = f"%{q}%"
            filters.append(
                or_(BlogPost.title.ilike(pattern), BlogPost.body.ilike(pattern))
            )
        stmt = select(BlogPost)
        count_stmt = select(BlogPost.id)
        for f in filters:
            stmt = stmt.where(f)
            count_stmt = count_stmt.where(f)
        total = len((await self.session.execute(count_stmt)).all())
        stmt = stmt.order_by(BlogPost.created_at.desc()).offset(pagination.offset).limit(
            pagination.limit
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all()), total

    async def get_by_slug(self, slug: str) -> BlogPost:
        result = await self.session.execute(
            select(BlogPost).where(BlogPost.slug == slug, BlogPost.published.is_(True))
        )
        post = result.scalar_one_or_none()
        if not post:
            raise NotFoundError()
        return post

    async def create(self, data: BlogPostCreate, author_id: uuid.UUID | None) -> BlogPost:
        post = BlogPost(
            title=data.title,
            slug=data.slug,
            body=data.body,
            published=data.published,
            author_id=author_id,
        )
        self.session.add(post)
        await self.session.flush()
        return post

    async def update(self, post_id: uuid.UUID, data: BlogPostUpdate) -> BlogPost:
        result = await self.session.execute(select(BlogPost).where(BlogPost.id == post_id))
        post = result.scalar_one_or_none()
        if not post:
            raise NotFoundError()
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(post, field, value)
        await self.session.flush()
        return post

    async def delete(self, post_id: uuid.UUID) -> None:
        result = await self.session.execute(select(BlogPost).where(BlogPost.id == post_id))
        post = result.scalar_one_or_none()
        if not post:
            raise NotFoundError()
        await self.session.delete(post)

    async def record_search(self, user_id: uuid.UUID, query: str) -> None:
        self.session.add(
            SearchHistory(user_id=user_id, context="blog", query=query.strip()[:512])
        )
        await self.session.flush()

    async def search_history(self, user_id: uuid.UUID, limit: int = 20) -> list[str]:
        result = await self.session.execute(
            select(SearchHistory.query)
            .where(SearchHistory.user_id == user_id, SearchHistory.context == "blog")
            .order_by(SearchHistory.created_at.desc())
            .limit(limit)
        )
        seen: set[str] = set()
        queries: list[str] = []
        for row in result.scalars().all():
            if row not in seen:
                seen.add(row)
                queries.append(row)
        return queries


def slugify(title: str) -> str:
    s = title.lower().strip()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    s = re.sub(r"[\s_-]+", "-", s)
    return s[:200] or "post"
