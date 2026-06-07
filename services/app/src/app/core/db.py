import re
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, declared_attr

from app.core.config import get_settings

_REGULAR_COMP = re.compile(r"((?<=[a-z\d])[A-Z]|(?!^)[A-Z](?=[a-z]))")


def _camel_to_snake(camel_string: str) -> str:
    return _REGULAR_COMP.sub(r"_\1", camel_string).lower()


class BaseDbModel(DeclarativeBase):
    @classmethod
    def _get_prefix(cls) -> str:
        return ""

    @declared_attr.directive
    @classmethod
    def __tablename__(cls) -> str:
        snake = _camel_to_snake(cls.__name__)
        prefix = cls._get_prefix()
        return f"{prefix}_{snake}" if prefix else snake


engine = create_async_engine(get_settings().db_url, echo=get_settings().db.echo)

SessionLocal = async_sessionmaker(engine, autoflush=False, expire_on_commit=False)


async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
