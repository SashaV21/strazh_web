import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import get_current_user, require_permission, require_verified_email
from app.auth.models import User
from app.core.db import SessionLocal, db_session
from app.core.exceptions import InvalidSubmissionContentError
from app.core.pagination import PaginationParams
from app.core.schemas.pagination_response import PaginatedResponse
from app.submissions.schemas import SubmissionRead, SubmissionReviewUpdate
from app.submissions.service import SubmissionService
from app.workers.tasks import enqueue_analysis
from strazh_contracts.fragment import ReportTier
from strazh_contracts.rag import AnalysisResult

router = APIRouter(prefix="/submissions", tags=["submissions"])
review_router = APIRouter(prefix="/review-queue", tags=["review-queue"])


async def get_submission_service(
    session: AsyncSession = Depends(db_session),
) -> SubmissionService:
    return SubmissionService(session)


async def _to_read(submission, service: SubmissionService, user: User) -> SubmissionRead:
    data = SubmissionRead.model_validate(submission)
    tier = await service.get_report_tier(user)
    data.report_tier = ReportTier(tier)
    return data


async def _run_analysis_background(submission_id: uuid.UUID) -> None:
    async with SessionLocal() as session:
        service = SubmissionService(session)
        await service.run_analysis(submission_id)


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def create_submission(
    background_tasks: BackgroundTasks,
    text: str | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    user: User = Depends(require_verified_email),
    session: AsyncSession = Depends(db_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    if file is not None:
        content = await file.read()
        submission = await service.create_from_file(
            user, file.filename or "upload.bin", content
        )
    elif text and text.strip():
        submission = await service.create_from_text(user, text)
    else:
        raise InvalidSubmissionContentError("Provide text or file")

    await session.commit()
    await session.refresh(submission)

    if service.should_use_arq():
        await enqueue_analysis(submission.id)
    else:
        background_tasks.add_task(_run_analysis_background, submission.id)

    return await _to_read(submission, service, user)


@router.get("")
async def list_submissions(
    status: str | None = Query(default=None, alias="status"),
    pagination: PaginationParams = Depends(),
    user: User = Depends(get_current_user),
    service: SubmissionService = Depends(get_submission_service),
) -> PaginatedResponse[SubmissionRead]:
    items, total = await service.list_for_user(user.id, pagination, status=status)
    reads = [await _to_read(s, service, user) for s in items]
    return PaginatedResponse(
        items=reads,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/pending-count")
async def pending_count(
    user: User = Depends(get_current_user),
    service: SubmissionService = Depends(get_submission_service),
) -> dict[str, int]:
    count = await service.count_pending_for_user(user.id)
    return {"count": count}


@router.get("/{submission_id}")
async def get_submission(
    submission_id: uuid.UUID,
    user: User = Depends(get_current_user),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    submission = await service.get_for_user(submission_id, user.id)
    return await _to_read(submission, service, user)


@router.post("/{submission_id}/retry", status_code=status.HTTP_202_ACCEPTED)
async def retry_submission(
    submission_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    user: User = Depends(require_verified_email),
    session: AsyncSession = Depends(db_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    submission = await service.retry_analysis(submission_id, user.id)
    await session.commit()
    await session.refresh(submission)

    if service.should_use_arq():
        await enqueue_analysis(submission.id)
    else:
        background_tasks.add_task(_run_analysis_background, submission.id)

    return await _to_read(submission, service, user)


admin_router = APIRouter(prefix="/admin/submissions", tags=["admin-submissions"])


@admin_router.get("/review-queue")
async def get_review_queue(
    result: AnalysisResult | None = Query(default=None),
    pagination: PaginationParams = Depends(),
    user: User = Depends(require_permission("submission:review")),
    service: SubmissionService = Depends(get_submission_service),
) -> PaginatedResponse[SubmissionRead]:
    items, total = await service.list_review_queue(
        pagination, result=result.value if result else None
    )
    reads = [await _to_read(s, service, user) for s in items]
    return PaginatedResponse(
        items=reads,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@review_router.get("")
async def get_lawyer_review_queue(
    pagination: PaginationParams = Depends(),
    user: User = Depends(require_permission("review:list")),
    service: SubmissionService = Depends(get_submission_service),
) -> PaginatedResponse[SubmissionRead]:
    items, total = await service.list_review_queue(pagination)
    reads = [await _to_read(s, service, user) for s in items]
    return PaginatedResponse(
        items=reads,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@review_router.get("/{submission_id}")
async def get_review_item(
    submission_id: uuid.UUID,
    user: User = Depends(require_permission("review:list")),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    submission = await service.get_by_id(submission_id)
    return await _to_read(submission, service, user)


@review_router.patch("/{submission_id}")
async def review_from_queue(
    submission_id: uuid.UUID,
    data: SubmissionReviewUpdate,
    user: User = Depends(require_permission("review:list")),
    session: AsyncSession = Depends(db_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    submission = await service.review_submission(submission_id, data)
    await session.commit()
    await session.refresh(submission)
    return await _to_read(submission, service, user)


@admin_router.patch("/{submission_id}/review")
async def review_submission(
    submission_id: uuid.UUID,
    data: SubmissionReviewUpdate,
    user: User = Depends(require_permission("submission:review")),
    session: AsyncSession = Depends(db_session),
    service: SubmissionService = Depends(get_submission_service),
) -> SubmissionRead:
    submission = await service.review_submission(submission_id, data)
    await session.commit()
    await session.refresh(submission)
    return await _to_read(submission, service, user)
