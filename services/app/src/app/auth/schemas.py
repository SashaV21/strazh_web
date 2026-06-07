import uuid
import datetime
from dataclasses import dataclass

from fastapi import Query
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class PermissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    inner_name: str
    outer_name: str
    description: str | None


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    description: str | None
    permissions: list[PermissionRead]


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    username: str
    email: str
    is_active: bool
    created_at: datetime.datetime
    roles: list[RoleRead]


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    email: EmailStr
    password: str = Field(min_length=8)
    password_confirm: str | None = Field(default=None, min_length=8)


class StatisticsSummaryRead(BaseModel):
    total_checks: int
    by_fragment_class: dict[str, int] = Field(default_factory=dict)
    by_ai_result: dict[str, int] = Field(default_factory=dict)
    pending_review: int


class SubscriptionMeRead(BaseModel):
    plan: str
    unlimited_checks: bool = False
    trial_checks_used: int = 0
    trial_checks_limit: int | None = None
    trial_remaining: int | None = None


class UserMeRead(UserRead):
    email_verified: bool = False
    subscription: SubscriptionMeRead | None = None
    trial_remaining: int | None = None
    permissions: list[str] = Field(default_factory=list)
    statistics_summary: StatisticsSummaryRead | None = None


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(min_length=8)
    new_password: str = Field(min_length=8)


class UserAdminUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=1, max_length=64)
    email: EmailStr | None = None
    is_active: bool | None = None


class UserRolesUpdate(BaseModel):
    role_ids: set[uuid.UUID]


class VerifyEmailCodeRequest(BaseModel):
    code: str = Field(min_length=4, max_length=8)


@dataclass
class UserFilterParams:
    is_active: bool | None = Query(default=None)
    username: str | None = Query(default=None)
