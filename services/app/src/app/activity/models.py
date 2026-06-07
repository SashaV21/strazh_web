import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class ActivityLog(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_activity_log"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), index=True
    )
    action: Mapped[str] = mapped_column(String(64))
    submission_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(),
        ForeignKey("strazh.strazh_submission.id", ondelete="SET NULL"),
        nullable=True,
    )
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON(), nullable=True)
