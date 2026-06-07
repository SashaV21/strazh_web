import datetime
import uuid
from typing import Any

from sqlalchemy import UUID, DateTime, func
from sqlalchemy.orm import Mapped, declared_attr, mapped_column

from app.core.db import BaseDbModel


class AuthBase(BaseDbModel):
    __abstract__ = True

    @classmethod
    def _get_prefix(cls) -> str:
        return "auth"

    @declared_attr.directive
    @classmethod
    def __table_args__(cls) -> Any:
        return {"schema": "auth"}


class StrazhBase(BaseDbModel):
    __abstract__ = True

    @classmethod
    def _get_prefix(cls) -> str:
        return "strazh"

    @declared_attr.directive
    @classmethod
    def __table_args__(cls) -> Any:
        return {"schema": "strazh"}


class DateMixin:
    __abstract__ = True

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        server_onupdate=func.now(),
    )


class UuidMixin:
    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(), primary_key=True, default=uuid.uuid4
    )
