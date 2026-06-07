import uuid

from sqlalchemy import select

from app.core.pagination import PaginationParams
from app.core.repository import BaseRepository
from app.submissions.models import Submission


class SubmissionRepository(BaseRepository[Submission]):
    async def get_by_id_for_user(
        self, submission_id: uuid.UUID, user_id: uuid.UUID
    ) -> Submission | None:
        result = await self.session.execute(
            select(Submission).where(
                Submission.id == submission_id,
                Submission.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_all_for_user(
        self, user_id: uuid.UUID, pagination: PaginationParams
    ) -> tuple[list[Submission], int]:
        return await self.get_all(
            pagination, filters=[Submission.user_id == user_id]
        )

    async def get_pending_for_user(
        self, user_id: uuid.UUID, pagination: PaginationParams
    ) -> tuple[list[Submission], int]:
        return await self.get_all(
            pagination,
            filters=[
                Submission.user_id == user_id,
                Submission.suspicious.is_(True),
                Submission.reviewed_by_expert.is_(False),
            ],
        )

    async def get_review_queue(
        self,
        pagination: PaginationParams,
        result: str | None = None,
    ) -> tuple[list[Submission], int]:
        filters = [
            Submission.suspicious.is_(True),
            Submission.reviewed_by_expert.is_(False),
        ]
        if result:
            filters.append(Submission.ai_result == result)
        return await self.get_all(pagination, filters=filters)

    async def count_pending_for_user(self, user_id: uuid.UUID) -> int:
        _, total = await self.get_pending_for_user(
            user_id, PaginationParams(limit=1, offset=0)
        )
        return total
