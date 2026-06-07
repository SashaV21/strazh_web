import datetime
import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class UserSubscription(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_user_subscription"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), unique=True
    )
    plan: Mapped[str] = mapped_column(String(20), default="trial")
    trial_checks_used: Mapped[int] = mapped_column(Integer(), default=0)
    trial_checks_limit: Mapped[int] = mapped_column(Integer(), default=5)
    starts_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    ends_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
