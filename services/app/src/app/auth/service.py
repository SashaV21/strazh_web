import asyncio
import datetime
import logging
import secrets
import uuid

from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import EmailVerification, Role, Session, User, UsersRoles
from app.billing.service import BillingService
from app.auth.repository import RoleRepository, UserRepository
from app.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    UserAdminUpdate,
    UserCreate,
    UserFilterParams,
)
from app.core.config import get_settings
from app.core.exceptions import (
    InvalidCredintalsError,
    InvalidTokenError,
    NotFoundError,
    PasswordMismatchError,
    RoleAlreadyAssignedError,
    RoleNotAssgnedError,
    UserAlreadyExistError,
)
from app.core.pagination import PaginationParams
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password_async,
    hash_token,
    verify_password_async,
)
from app.core.utils.utc_now import utc_now

logger = logging.getLogger(__name__)
EMAIL_VERIFY_HOURS = 48


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)
        self.roles = RoleRepository(session)

    async def register(
        self, data: UserCreate, default_role_name: str = "trial_user"
    ) -> User:
        if data.password_confirm is not None and data.password != data.password_confirm:
            raise PasswordMismatchError()

        stmt = select(User).where(
            (User.username == data.username) | (User.email == data.email)
        )
        existing = await self.session.execute(stmt)
        if existing.scalar_one_or_none():
            raise UserAlreadyExistError()

        hashed = await hash_password_async(data.password)
        user = User(
            username=data.username,
            email=data.email,
            hashed_password=hashed,
            roles=[],
        )
        self.session.add(user)

        default_role = await self.roles.get_by_name(default_role_name)
        if not default_role:
            default_role = await self.roles.get_by_name("reader")
        if default_role:
            user.roles.append(default_role)

        await self.session.flush()
        billing = BillingService(self.session)
        await billing.ensure_subscription(user.id)
        await self._create_email_verification(user.id)
        result = await self.users.get_by_id(user.id)
        assert result is not None
        return result

    async def _create_email_verification(self, user_id: uuid.UUID) -> str:
        from app.auth.email_sender import send_verification_email

        user = await self.get_user_by_id(user_id)
        token = secrets.token_urlsafe(32)
        code = f"{secrets.randbelow(1_000_000):06d}"
        verification = EmailVerification(
            user_id=user_id,
            token=token,
            code=code,
            expires_at=utc_now() + datetime.timedelta(hours=EMAIL_VERIFY_HOURS),
        )
        self.session.add(verification)
        await self.session.flush()

        settings = get_settings()
        verify_link = (
            f"{settings.app.frontend_url.rstrip('/')}/verify-email?token={token}"
        )
        asyncio.create_task(
            asyncio.to_thread(send_verification_email, user.email, code, verify_link)
        )
        logger.info(
            "Verification for %s: code=%s token=%s link=%s",
            user.email,
            code,
            token,
            verify_link,
        )
        return token

    async def _confirm_verification(self, verification: EmailVerification) -> User:
        user = await self.get_user_by_id(verification.user_id)
        user.email_verified_at = utc_now()
        verification.used_at = utc_now()
        await self.session.flush()
        return user

    async def verify_email(self, token: str) -> User:
        result = await self.session.execute(
            select(EmailVerification).where(EmailVerification.token == token)
        )
        verification = result.scalar_one_or_none()
        if not verification or verification.used_at:
            raise InvalidTokenError()
        if verification.expires_at < utc_now():
            raise InvalidTokenError()
        return await self._confirm_verification(verification)

    async def verify_email_code(self, user_id: uuid.UUID, code: str) -> User:
        normalized = code.strip()
        result = await self.session.execute(
            select(EmailVerification)
            .where(
                EmailVerification.user_id == user_id,
                EmailVerification.code == normalized,
                EmailVerification.used_at.is_(None),
            )
            .order_by(EmailVerification.created_at.desc())
        )
        verification = result.scalars().first()
        if not verification:
            raise InvalidTokenError()
        if verification.expires_at < utc_now():
            raise InvalidTokenError()
        return await self._confirm_verification(verification)

    async def resend_verification(self, user_id: uuid.UUID) -> str:
        user = await self.get_user_by_id(user_id)
        if user.email_verified_at:
            return ""
        return await self._create_email_verification(user_id)

    @staticmethod
    def is_email_verified(user: User) -> bool:
        return user.email_verified_at is not None

    @staticmethod
    def collect_permissions(user: User) -> list[str]:
        perms: set[str] = set()
        for role in user.roles:
            for perm in role.permissions:
                perms.add(perm.inner_name)
        return sorted(perms)

    async def login(self, data: LoginRequest) -> tuple[str, str]:
        login_id = data.username.strip()
        stmt = select(User).where(
            (User.username == login_id) | (User.email == login_id)
        )
        result = await self.session.execute(stmt)
        user = result.scalar_one_or_none()

        if not user or not await verify_password_async(
            data.password, user.hashed_password
        ):
            raise InvalidCredintalsError()

        if not user.is_active:
            raise InvalidCredintalsError()

        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token()
        auth_session = Session(
            user_id=user.id,
            access_token=hash_token(access_token),
            refresh_token=hash_token(refresh_token),
            access_expires_at=utc_now()
            + datetime.timedelta(minutes=get_settings().auth.access_token_expire),
            refresh_expires_at=utc_now()
            + datetime.timedelta(minutes=get_settings().auth.refresh_token_expire),
            is_revoked=False,
        )
        self.session.add(auth_session)
        await self.session.flush()
        return access_token, refresh_token

    async def refresh(self, data: RefreshRequest) -> tuple[str, str]:
        token_hash = hash_token(data.refresh_token)
        stmt = select(Session).where(Session.refresh_token == token_hash)
        result = await self.session.execute(stmt)

        old_session = result.scalar_one_or_none()
        if not old_session or old_session.is_revoked:
            raise InvalidTokenError()
        if old_session.refresh_expires_at < utc_now():
            raise InvalidTokenError()

        old_session.is_revoked = True
        old_session.refresh_used_at = utc_now()
        access_token = create_access_token(old_session.user_id)
        refresh_token = create_refresh_token()

        new_session = Session(
            user_id=old_session.user_id,
            access_token=hash_token(access_token),
            refresh_token=hash_token(refresh_token),
            access_expires_at=utc_now()
            + datetime.timedelta(minutes=get_settings().auth.access_token_expire),
            refresh_expires_at=utc_now()
            + datetime.timedelta(minutes=get_settings().auth.refresh_token_expire),
            is_revoked=False,
        )
        self.session.add(new_session)
        await self.session.flush()
        return access_token, refresh_token

    @staticmethod
    def has_permission(user: User, permission: str) -> bool:
        for role in user.roles:
            for perm in role.permissions:
                if perm.inner_name == permission:
                    return True
        return False

    async def logout(self, auth_session: Session) -> None:
        auth_session.is_revoked = True
        await self.session.flush([auth_session])

    async def logout_all(self, user_id: uuid.UUID) -> None:
        stmt = (
            update(Session)
            .where(Session.user_id == user_id, Session.is_revoked.is_(False))
            .values(is_revoked=True)
        )
        await self.session.execute(stmt)

    async def revoke_other_session(
        self, user_id: uuid.UUID, current_session_id: uuid.UUID
    ) -> None:
        stmt = (
            update(Session)
            .where(
                Session.user_id == user_id,
                Session.id != current_session_id,
                Session.is_revoked.is_(False),
            )
            .values(is_revoked=True)
        )
        await self.session.execute(stmt)

    async def change_password(
        self, auth_session: Session, data: ChangePasswordRequest
    ) -> None:
        user = auth_session.user
        if not await verify_password_async(data.old_password, user.hashed_password):
            raise InvalidCredintalsError()

        user.hashed_password = await hash_password_async(data.new_password)
        await self.revoke_other_session(user.id, auth_session.id)
        await self.session.flush()

    async def get_all_users(
        self, pagination: PaginationParams, filters: UserFilterParams
    ) -> tuple[list[User], int]:
        return await self.users.get_all_users(pagination, filters)

    async def get_user_by_id(self, user_id: uuid.UUID) -> User:
        user = await self.users.get_by_id(user_id)
        if not user:
            raise NotFoundError()
        return user

    async def update_user_by_admin(
        self, user_id: uuid.UUID, data: UserAdminUpdate
    ) -> User:
        user = await self.get_user_by_id(user_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(user, field, value)
        await self.session.flush()
        return user

    async def delete_user_by_id(self, user_id: uuid.UUID) -> None:
        user = await self.get_user_by_id(user_id)
        user.is_active = False
        await self.logout_all(user.id)
        await self.session.flush()

    async def get_all_roles(self) -> list[Role]:
        roles, _ = await self.roles.get_all(PaginationParams(limit=100, offset=0))
        return roles

    async def assign_role(self, user_id: uuid.UUID, role_id: uuid.UUID) -> None:
        if not await self.users.exist_by_id(user_id):
            raise NotFoundError()
        if not await self.roles.exist_by_id(role_id):
            raise NotFoundError()

        stmt = (
            insert(UsersRoles)
            .values(user_id=user_id, role_id=role_id)
            .on_conflict_do_nothing()
            .returning(UsersRoles.user_id)
        )
        result = await self.session.execute(stmt)
        if result.scalar_one_or_none() is None:
            raise RoleAlreadyAssignedError()
        await self.session.flush()

    async def remove_user_role(
        self, user_id: uuid.UUID, role_id: uuid.UUID
    ) -> None:
        if not await self.users.exist_by_id(user_id):
            raise NotFoundError()

        stmt = (
            delete(UsersRoles)
            .where(UsersRoles.user_id == user_id, UsersRoles.role_id == role_id)
            .returning(UsersRoles.user_id)
        )
        result = await self.session.execute(stmt)
        if result.scalar_one_or_none() is None:
            raise RoleNotAssgnedError()
        await self.session.flush()

    async def set_user_roles(
        self, user_id: uuid.UUID, role_ids: set[uuid.UUID]
    ) -> None:
        if not await self.users.exist_by_id(user_id):
            raise NotFoundError()

        if role_ids:
            existing_role_ids = await self.roles.get_existing_ids(role_ids)
            if role_ids - existing_role_ids:
                raise NotFoundError()

        stmt = select(UsersRoles.role_id).where(UsersRoles.user_id == user_id)
        result = await self.session.execute(stmt)
        current_role_ids = set(result.scalars().all())

        to_add = role_ids - current_role_ids
        to_remove = current_role_ids - role_ids

        if to_remove:
            await self.session.execute(
                delete(UsersRoles).where(
                    UsersRoles.user_id == user_id,
                    UsersRoles.role_id.in_(to_remove),
                )
            )

        if to_add:
            await self.session.execute(
                insert(UsersRoles).values(
                    [{"user_id": user_id, "role_id": rid} for rid in to_add]
                )
            )

        await self.session.flush()
