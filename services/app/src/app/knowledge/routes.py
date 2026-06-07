import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import get_optional_user, require_permission
from app.auth.models import User
from app.core.db import db_session
from app.core.pagination import PaginationParams
from app.core.schemas.pagination_response import PaginatedResponse
from app.knowledge.schemas import (
    CustomLawCreate,
    LawItem,
    LawsCatalogResponse,
    PracticeItemCreate,
    PracticeItemRead,
)
from app.knowledge.service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["knowledge"])
admin_router = APIRouter(prefix="/admin/knowledge", tags=["admin-knowledge"])


async def get_knowledge_service(
    session: AsyncSession = Depends(db_session),
) -> KnowledgeService:
    return KnowledgeService(session)


@router.get("/laws", response_model=LawsCatalogResponse)
async def list_laws(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    user: User | None = Depends(get_optional_user),
    session: AsyncSession = Depends(db_session),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> LawsCatalogResponse:
    if user and q:
        await service.record_search(user.id, q)
        await session.commit()
    return await service.list_laws(q=q, category=category)


@router.get("/laws/{law_id}", response_model=LawItem)
async def get_law(
    law_id: str,
    service: KnowledgeService = Depends(get_knowledge_service),
) -> LawItem:
    law = await service.get_law(law_id)
    if not law:
        raise HTTPException(status_code=404, detail="Law not found")
    return law


@router.get("/practice")
async def list_practice(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    pagination: PaginationParams = Depends(),
    user: User = Depends(require_permission("kb:read")),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> PaginatedResponse[PracticeItemRead]:
    items, total = await service.list_practice(pagination, q=q, category=category)
    return PaginatedResponse(
        items=[PracticeItemRead.model_validate(i) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/search-history")
async def knowledge_search_history(
    user: User = Depends(require_permission("kb:read")),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> list[str]:
    return await service.search_history(user.id)


@admin_router.post("/laws", status_code=201)
async def create_law(
    data: CustomLawCreate,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> LawItem:
    law = await service.add_custom_law(data)
    await session.commit()
    return law


@admin_router.post("/practice", status_code=201)
async def create_practice(
    data: PracticeItemCreate,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> PracticeItemRead:
    item = await service.upsert_practice(data)
    await session.commit()
    return PracticeItemRead.model_validate(item)


@admin_router.delete("/laws/{law_id}", status_code=204)
async def delete_law(
    law_id: str,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> None:
    await service.delete_custom_law(law_id)
    await session.commit()


@admin_router.delete("/practice/{item_id}", status_code=204)
async def delete_practice(
    item_id: uuid.UUID,
    user: User = Depends(require_permission("content:manage")),
    session: AsyncSession = Depends(db_session),
    service: KnowledgeService = Depends(get_knowledge_service),
) -> None:
    await service.delete_practice(item_id)
    await session.commit()
