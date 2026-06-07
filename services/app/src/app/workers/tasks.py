import uuid

from arq import create_pool
from arq.connections import RedisSettings

from app.core.config import get_settings


async def analyze_submission_task(ctx, submission_id: str) -> None:
    from app.core.db import SessionLocal
    from app.submissions.service import SubmissionService

    async with SessionLocal() as session:
        service = SubmissionService(session)
        await service.run_analysis(uuid.UUID(submission_id))


async def enqueue_analysis(submission_id: uuid.UUID) -> None:
    if not get_settings().use_arq_worker:
        return
    redis = await create_pool(RedisSettings.from_dsn(get_settings().redis.url))
    await redis.enqueue_job("analyze_submission_task", str(submission_id))
    await redis.close()


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(get_settings().redis.url)
    functions = [analyze_submission_task]
    max_jobs = 2
