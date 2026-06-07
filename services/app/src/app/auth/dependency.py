from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth.models import Role, Session, User
from app.auth.service import AuthService
from app.core.config import get_settings
from app.core.db import db_session
from app.core.exceptions import EmailNotVerifiedError, FobiddenError, InvalidTokenError
from app.core.security import decode_access_token, hash_token
from app.core.utils.utc_now import utc_now

bearer_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{get_settings().app.api_prefix}/auth/login-form",
    description="Bearer (JWT) Auth",
    auto_error=False,
)


async def _resolve_session(token: str, session: AsyncSession) -> Session:
    decode_access_token(token)
    token_hash = hash_token(token)
    result = await session.execute(
        select(Session)
        .where(Session.access_token == token_hash)
        .options(
            selectinload(Session.user)
            .selectinload(User.roles)
            .joinedload(Role.permissions)
        )
    )
    auth_session = result.scalar_one_or_none()

    if not auth_session:
        raise InvalidTokenError()
    if auth_session.is_revoked:
        raise InvalidTokenError()
    if auth_session.access_expires_at < utc_now():
        raise InvalidTokenError()

    return auth_session


async def get_current_session(
    token: str | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(db_session),
) -> Session:
    if not token:
        raise InvalidTokenError()
    try:
        return await _resolve_session(token, session)
    except InvalidTokenError:
        raise


async def get_current_user(
    auth_session: Session = Depends(get_current_session),
) -> User:
    user = auth_session.user
    if not user.is_active:
        raise InvalidTokenError()
    return user


def require_permission(permission: str):
    async def dependency(user: User = Depends(get_current_user)) -> User:
        if not AuthService.has_permission(user, permission):
            raise FobiddenError()
        return user

    return dependency


async def get_auth_service(
    session: AsyncSession = Depends(db_session),
) -> AuthService:
    return AuthService(session)


async def require_verified_email(
    user: User = Depends(get_current_user),
) -> User:
    if not AuthService.is_email_verified(user):
        raise EmailNotVerifiedError()
    return user


async def get_optional_user(
    token: str | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(db_session),
) -> User | None:
    if not token:
        return None
    try:
        auth_session = await _resolve_session(token, session)
        user = auth_session.user
        if not user.is_active:
            return None
        return user
    except InvalidTokenError:
        return None
