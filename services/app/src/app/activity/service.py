import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.activity.models import ActivityLog


class ActivityService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def log(
        self,
        user_id: uuid.UUID,
        action: str,
        submission_id: uuid.UUID | None = None,
        metadata: dict | None = None,
    ) -> ActivityLog:
        entry = ActivityLog(
            user_id=user_id,
            action=action,
            submission_id=submission_id,
            metadata_=metadata,
        )
        self.session.add(entry)
        await self.session.flush()
        return entry
