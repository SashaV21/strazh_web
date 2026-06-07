from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import get_current_user
from app.auth.models import User
from app.auth.service import AuthService
from app.billing.schemas import SelectPlanRequest, SubscriptionRead
from app.billing.service import BillingService
from app.core.db import db_session
from app.core.exceptions import FobiddenError

router = APIRouter(prefix="/subscription", tags=["subscription"])


async def get_billing_service(
    session: AsyncSession = Depends(db_session),
) -> BillingService:
    return BillingService(session)


@router.post("/select-plan", status_code=status.HTTP_200_OK)
async def select_plan(
    data: SelectPlanRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
    service: BillingService = Depends(get_billing_service),
) -> SubscriptionRead:
    is_admin = AuthService.has_permission(user, "user:update")
    if not is_admin and data.plan.value != "trial":
        raise FobiddenError()
    sub = await service.select_plan(user.id, data.plan.value)
    await session.commit()
    return subscription_to_read(sub, service)


def subscription_to_read(sub, service: BillingService) -> SubscriptionRead:
    payload = service.subscription_me_payload(sub)
    return SubscriptionRead(
        id=sub.id,
        user_id=sub.user_id,
        starts_at=sub.starts_at,
        ends_at=sub.ends_at,
        **payload,
    )
