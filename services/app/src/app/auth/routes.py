import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import (
    get_auth_service,
    get_current_session,
    get_current_user,
    require_permission,
)
from app.auth.models import Session, User
from app.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    RoleRead,
    StatisticsSummaryRead,
    SubscriptionMeRead,
    TokenResponse,
    UserAdminUpdate,
    UserCreate,
    UserFilterParams,
    UserMeRead,
    UserRead,
    UserRolesUpdate,
    VerifyEmailCodeRequest,
)
from app.auth.service import AuthService
from app.billing.service import BillingService
from app.statistics.service import StatisticsService
from app.core.config import get_settings
from app.core.db import db_session
from app.core.pagination import PaginationParams
from app.core.schemas.pagination_response import PaginatedResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def post_register(
    data: UserCreate,
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    user = await service.register(data)
    await session.commit()
    return UserRead.model_validate(user)


@router.post("/login")
async def post_login(
    data: LoginRequest,
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    access_token, refresh_token = await service.login(data)
    await session.commit()
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh")
async def post_refresh(
    data: RefreshRequest,
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    access_token, refresh_token = await service.refresh(data)
    await session.commit()
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.get("/me")
async def get_me(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
) -> UserMeRead:
    billing = BillingService(session)
    sub = await billing.ensure_subscription(user.id)
    stats = await StatisticsService(session).summary(user.id)
    base = UserRead.model_validate(user)
    return UserMeRead(
        **base.model_dump(),
        email_verified=AuthService.is_email_verified(user),
        permissions=AuthService.collect_permissions(user),
        trial_remaining=billing.trial_remaining(sub),
        subscription=SubscriptionMeRead(**billing.subscription_me_payload(sub)),
        statistics_summary=StatisticsSummaryRead.model_validate(stats.model_dump()),
    )


@router.get("/verify-email")
async def verify_email(
    token: str,
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> dict[str, str]:
    await service.verify_email(token)
    await session.commit()
    return {"status": "verified"}


@router.post("/verify-email/code")
async def verify_email_code(
    data: VerifyEmailCodeRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> dict[str, str]:
    await service.verify_email_code(user.id, data.code)
    await session.commit()
    return {"status": "verified"}


@router.post("/resend-verification", status_code=status.HTTP_204_NO_CONTENT)
async def resend_verification(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> None:
    await service.resend_verification(user.id)
    await session.commit()


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def post_logout(
    auth_session: Session = Depends(get_current_session),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> None:
    await service.logout(auth_session)
    await session.commit()


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
async def post_logout_all(
    auth_session: Session = Depends(get_current_session),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> None:
    await service.logout_all(auth_session.user_id)
    await session.commit()


@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
async def patch_me_password(
    data: ChangePasswordRequest,
    auth_session: Session = Depends(get_current_session),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> None:
    await service.change_password(auth_session, data)
    await session.commit()


@router.get("/users")
async def get_users(
    pagination: PaginationParams = Depends(),
    filters: UserFilterParams = Depends(),
    user: User = Depends(require_permission("user:read")),
    service: AuthService = Depends(get_auth_service),
) -> PaginatedResponse[UserRead]:
    users, total = await service.get_all_users(pagination, filters)
    return PaginatedResponse(
        items=[UserRead.model_validate(u) for u in users],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/users/{user_id}")
async def get_user(
    user_id: uuid.UUID,
    user: User = Depends(require_permission("user:read")),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    found_user = await service.get_user_by_id(user_id)
    return UserRead.model_validate(found_user)


@router.patch("/users/{user_id}")
async def patch_user(
    user_id: uuid.UUID,
    data: UserAdminUpdate,
    user: User = Depends(require_permission("user:update")),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    updated_user = await service.update_user_by_admin(user_id, data)
    await session.commit()
    return UserRead.model_validate(updated_user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: uuid.UUID,
    user: User = Depends(require_permission("user:delete")),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> None:
    await service.delete_user_by_id(user_id)
    await session.commit()


@router.get("/roles")
async def get_roles(
    user: User = Depends(require_permission("role:read")),
    service: AuthService = Depends(get_auth_service),
) -> list[RoleRead]:
    roles = await service.get_all_roles()
    return [RoleRead.model_validate(r) for r in roles]


@router.post("/users/{user_id}/roles/{role_id}")
async def post_user_for_role(
    user_id: uuid.UUID,
    role_id: uuid.UUID,
    user: User = Depends(require_permission("user:manage_roles")),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    await service.assign_role(user_id, role_id)
    await session.commit()
    updated_user = await service.get_user_by_id(user_id)
    return UserRead.model_validate(updated_user)


@router.delete("/users/{user_id}/roles/{role_id}")
async def delete_role_from_user(
    user_id: uuid.UUID,
    role_id: uuid.UUID,
    user: User = Depends(require_permission("user:manage_roles")),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    await service.remove_user_role(user_id, role_id)
    await session.commit()
    updated_user = await service.get_user_by_id(user_id)
    return UserRead.model_validate(updated_user)


@router.put("/users/{user_id}/roles")
async def put_user_roles(
    user_id: uuid.UUID,
    data: UserRolesUpdate,
    user: User = Depends(require_permission("user:manage_roles")),
    session: AsyncSession = Depends(db_session),
    service: AuthService = Depends(get_auth_service),
) -> UserRead:
    await service.set_user_roles(user_id, data.role_ids)
    await session.commit()
    updated_user = await service.get_user_by_id(user_id)
    return UserRead.model_validate(updated_user)


if get_settings().app.show_swagger:

    @router.post("/login-form", include_in_schema=False)
    async def post_login_form(
        data: Annotated[OAuth2PasswordRequestForm, Depends()],
        session: AsyncSession = Depends(db_session),
        service: AuthService = Depends(get_auth_service),
    ) -> dict:
        login_data = LoginRequest(username=data.username, password=data.password)
        access_token, _ = await service.login(login_data)
        await session.commit()
        return {"access_token": access_token, "token_type": "bearer"}
