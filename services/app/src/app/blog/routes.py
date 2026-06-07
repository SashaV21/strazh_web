import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import get_optional_user, require_permission
from app.auth.models import User
from app.blog.schemas import BlogPostCreate, BlogPostRead, BlogPostUpdate
from app.blog.service import BlogService
from app.core.db import db_session
from app.core.pagination import PaginationParams
from app.core.schemas.pagination_response import PaginatedResponse

router = APIRouter(prefix="/blog", tags=["blog"])
admin_router = APIRouter(prefix="/admin/blog", tags=["admin-blog"])


async def get_blog_service(session: AsyncSession = Depends(db_session)) -> BlogService:
    return BlogService(session)


@router.get("/posts")
async def list_posts(
    q: str | None = Query(default=None),
    pagination: PaginationParams = Depends(),
    user: User | None = Depends(get_optional_user),
    session: AsyncSession = Depends(db_session),
    service: BlogService = Depends(get_blog_service),
) -> PaginatedResponse[BlogPostRead]:
    if q and user:
        await service.record_search(user.id, q)
        await session.commit()
    items, total = await service.list_posts(pagination, q=q)
    return PaginatedResponse(
        items=[BlogPostRead.model_validate(p) for p in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/posts/{slug}")
async def get_post(
    slug: str,
    service: BlogService = Depends(get_blog_service),
) -> BlogPostRead:
    post = await service.get_by_slug(slug)
    return BlogPostRead.model_validate(post)


@router.get("/search-history")
async def blog_search_history(
    user: User = Depends(require_permission("blog:read")),
    service: BlogService = Depends(get_blog_service),
) -> list[str]:
    return await service.search_history(user.id)


@admin_router.post("/posts", status_code=201)
async def create_post(
    data: BlogPostCreate,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: BlogService = Depends(get_blog_service),
) -> BlogPostRead:
    post = await service.create(data, user.id)
    await session.commit()
    return BlogPostRead.model_validate(post)


@admin_router.patch("/posts/{post_id}")
async def update_post(
    post_id: uuid.UUID,
    data: BlogPostUpdate,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: BlogService = Depends(get_blog_service),
) -> BlogPostRead:
    post = await service.update(post_id, data)
    await session.commit()
    return BlogPostRead.model_validate(post)


@admin_router.delete("/posts/{post_id}", status_code=204)
async def delete_post(
    post_id: uuid.UUID,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: BlogService = Depends(get_blog_service),
) -> None:
    await service.delete(post_id)
    await session.commit()
