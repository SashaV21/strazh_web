import uuid

from sqlalchemy import Boolean, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class Submission(UuidMixin, DateMixin, StrazhBase):
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), index=True
    )
    content_type: Mapped[str] = mapped_column(String(10))
    raw_content: Mapped[str | None] = mapped_column(Text())
    analysis_status: Mapped[str] = mapped_column(String(20), default="pending")
    suspicious: Mapped[bool] = mapped_column(Boolean(), default=False)
    reviewed_by_expert: Mapped[bool] = mapped_column(Boolean(), default=False)
    ai_response: Mapped[str | None] = mapped_column(Text())
    final_response: Mapped[str | None] = mapped_column(Text())
    ai_confidence: Mapped[float | None] = mapped_column(Float())
    ai_result: Mapped[str | None] = mapped_column(String(20))
    ai_comment: Mapped[str | None] = mapped_column(Text())
    ai_laws: Mapped[list | None] = mapped_column(JSON())
    fragment_class: Mapped[str | None] = mapped_column(String(32))
    task_name: Mapped[str | None] = mapped_column(String(255))
    fragment_description: Mapped[str | None] = mapped_column(Text())
    grammar_ok: Mapped[bool | None] = mapped_column(Boolean())
    grammar_issues: Mapped[list | None] = mapped_column(JSON())
    template_data: Mapped[dict | None] = mapped_column(JSON())
