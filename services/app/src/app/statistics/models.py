import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class GeneratedReport(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_generated_report"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    body: Mapped[str] = mapped_column(Text())
    data: Mapped[dict | None] = mapped_column(JSON(), nullable=True)
