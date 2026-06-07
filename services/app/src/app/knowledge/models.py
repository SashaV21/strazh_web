from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import DateMixin, StrazhBase, UuidMixin


class PracticeItem(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_practice_item"

    title: Mapped[str] = mapped_column(String(255))
    category: Mapped[str] = mapped_column(String(64), index=True)
    summary: Mapped[str] = mapped_column(Text())
    url: Mapped[str | None] = mapped_column(String(512), nullable=True)


class CustomLaw(UuidMixin, DateMixin, StrazhBase):
    __tablename__ = "strazh_custom_law"

    title: Mapped[str] = mapped_column(String(512))
    url: Mapped[str] = mapped_column(String(512), default="")
    category: Mapped[str] = mapped_column(String(64), default="Прочее")
    external_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
