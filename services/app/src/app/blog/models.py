import uuid

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class BlogPost(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_blog_post"

    title: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    body: Mapped[str] = mapped_column(Text())
    published: Mapped[bool] = mapped_column(Boolean(), default=True)
    author_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="SET NULL"), nullable=True
    )


class SearchHistory(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_search_history"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(), ForeignKey("auth.auth_user.id", ondelete="CASCADE"), index=True
    )
    context: Mapped[str] = mapped_column(String(32))
    query: Mapped[str] = mapped_column(String(512))
