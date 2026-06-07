import uuid

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import require_permission
from app.auth.models import User
from app.auth.schemas import UserFilterParams, UserRead
from app.auth.service import AuthService
from app.billing.routes import subscription_to_read
from app.billing.schemas import SubscriptionRead
from app.billing.service import BillingService
from app.core.db import db_session
from app.core.pagination import PaginationParams
from app.core.schemas.pagination_response import PaginatedResponse
from strazh_contracts.fragment import SubscriptionPlan

router = APIRouter(prefix="/admin/users", tags=["admin-users"])


class AdminUserRead(UserRead):
    subscription: SubscriptionRead | None = None


class AdminSetPlanRequest(BaseModel):
    plan: SubscriptionPlan
    reset_trial_checks: bool = Field(
        default=False,
        description="Сбросить счётчик пробных проверок (только для trial)",
    )


@router.get("", name="list_users")
@router.get("/", include_in_schema=False)
async def list_users_with_subscriptions(
    pagination: PaginationParams = Depends(),
    filters: UserFilterParams = Depends(),
    user: User = Depends(require_permission("user:read")),
    session: AsyncSession = Depends(db_session),
) -> PaginatedResponse[AdminUserRead]:
    auth = AuthService(session)
    billing = BillingService(session)
    users, total = await auth.get_all_users(pagination, filters)
    items: list[AdminUserRead] = []
    for u in users:
        sub = await billing.ensure_subscription(u.id)
        base = UserRead.model_validate(u)
        items.append(
            AdminUserRead(
                **base.model_dump(),
                subscription=subscription_to_read(sub, billing),
            )
        )
    return PaginatedResponse(
        items=items,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.put("/{user_id}/plan")
async def set_user_plan(
    user_id: uuid.UUID,
    data: AdminSetPlanRequest,
    user: User = Depends(require_permission("user:update")),
    session: AsyncSession = Depends(db_session),
) -> AdminUserRead:
    auth = AuthService(session)
    billing = BillingService(session)
    await auth.get_user_by_id(user_id)
    sub = await billing.admin_set_plan(
        user_id,
        data.plan.value,
        reset_trial_checks=data.reset_trial_checks,
    )
    await session.commit()
    refreshed = await auth.get_user_by_id(user_id)
    base = UserRead.model_validate(refreshed)
    return AdminUserRead(
        **base.model_dump(),
        subscription=subscription_to_read(sub, billing),
    )
