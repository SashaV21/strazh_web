import uuid
import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.models import AuthBase, UuidMixin


class UsersRoles(AuthBase):
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth.auth_user.id", ondelete="CASCADE"), primary_key=True
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth.auth_role.id", ondelete="CASCADE"), primary_key=True
    )


class RolesPermissions(AuthBase):
    role_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth.auth_role.id", ondelete="CASCADE"), primary_key=True
    )
    permission_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth.auth_permission.id", ondelete="CASCADE"),
        primary_key=True,
    )


class User(UuidMixin, AuthBase):
    username: Mapped[str] = mapped_column(String(64), unique=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean(), server_default="true")
    email_verified_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    roles: Mapped[list["Role"]] = relationship(
        back_populates="users", secondary="auth.auth_users_roles"
    )
    sessions: Mapped[list["Session"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    updated_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
    )


class Role(UuidMixin, AuthBase):
    name: Mapped[str] = mapped_column(String(64), unique=True)
    description: Mapped[str | None] = mapped_column(Text())

    permissions: Mapped[list["Permission"]] = relationship(
        back_populates="roles", secondary="auth.auth_roles_permissions"
    )

    users: Mapped[list["User"]] = relationship(
        back_populates="roles", secondary="auth.auth_users_roles"
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    updated_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
    )


class Permission(UuidMixin, AuthBase):
    inner_name: Mapped[str] = mapped_column(String(128), unique=True)
    outer_name: Mapped[str] = mapped_column(String(128), unique=True)
    description: Mapped[str | None] = mapped_column(Text())

    roles: Mapped[list["Role"]] = relationship(
        back_populates="permissions", secondary="auth.auth_roles_permissions"
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    updated_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
    )


class EmailVerification(UuidMixin, AuthBase):
    __tablename__ = "auth_email_verification"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), index=True
    )
    token: Mapped[str] = mapped_column(String(64), unique=True)
    code: Mapped[str | None] = mapped_column(String(8), nullable=True)
    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Session(UuidMixin, AuthBase):
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE")
    )
    access_token: Mapped[str] = mapped_column(
        String(64), unique=True, index=True
    )
    refresh_token: Mapped[str] = mapped_column(
        String(64), unique=True, index=True
    )
    access_expires_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True)
    )
    refresh_expires_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True)
    )
    refresh_used_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    is_revoked: Mapped[bool] = mapped_column(Boolean(), server_default="false")

    user: Mapped["User"] = relationship(back_populates="sessions")
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
