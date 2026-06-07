import uuid

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependency import get_current_user, require_permission
from app.auth.models import User
from app.core.db import db_session
from app.statistics.schemas import ReportCreate, ReportRead, StatisticsSummary
from app.statistics.service import StatisticsService

router = APIRouter(prefix="/statistics", tags=["statistics"])


async def get_stats_service(session: AsyncSession = Depends(db_session)) -> StatisticsService:
    return StatisticsService(session)


@router.get("/summary")
async def get_summary(
    user: User = Depends(get_current_user),
    service: StatisticsService = Depends(get_stats_service),
) -> StatisticsSummary:
    return await service.summary(user.id)


@router.post("/reports", status_code=201)
async def create_report(
    data: ReportCreate,
    user: User = Depends(require_permission("stats:read")),
    session: AsyncSession = Depends(db_session),
    service: StatisticsService = Depends(get_stats_service),
) -> ReportRead:
    report = await service.generate_report(user.id, data)
    await session.commit()
    return ReportRead.model_validate(report)


@router.get("/reports")
async def list_reports(
    user: User = Depends(require_permission("stats:read")),
    service: StatisticsService = Depends(get_stats_service),
) -> list[ReportRead]:
    reports = await service.list_reports(user.id)
    return [ReportRead.model_validate(r) for r in reports]


@router.get("/reports/{report_id}")
async def get_report(
    report_id: uuid.UUID,
    user: User = Depends(require_permission("stats:read")),
    service: StatisticsService = Depends(get_stats_service),
) -> ReportRead:
    report = await service.get_report(report_id, user.id)
    return ReportRead.model_validate(report)


@router.get("/reports/{report_id}/export")
async def export_report(
    report_id: uuid.UUID,
    user: User = Depends(require_permission("report:export")),
    service: StatisticsService = Depends(get_stats_service),
) -> PlainTextResponse:
    csv_data = await service.export_csv(report_id, user.id)
    return PlainTextResponse(
        csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="report-{report_id}.csv"'},
    )
