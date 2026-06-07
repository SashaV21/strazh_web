import csv
import io
import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.statistics.models import GeneratedReport
from app.statistics.schemas import ReportCreate, StatisticsSummary
from app.submissions.models import Submission

_FRAGMENT_LABELS = {
    "bad": "Существенные недостатки",
    "unfinished": "Не закончено",
    "needs_explanation": "Требует пояснения",
    "unknown": "Не определено",
}

_AI_LABELS = {
    "legal": "Законно",
    "illegal": "Незаконно",
    "consultation": "Консультация",
    "unknown": "Не определено",
}


def _label_map(raw: dict[str, int], labels: dict[str, str]) -> dict[str, int]:
    return {labels.get(k, k): v for k, v in raw.items()}


class StatisticsService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def summary(self, user_id: uuid.UUID) -> StatisticsSummary:
        total_r = await self.session.execute(
            select(func.count()).select_from(Submission).where(Submission.user_id == user_id)
        )
        total = total_r.scalar() or 0

        by_fragment: dict[str, int] = {}
        frag_r = await self.session.execute(
            select(Submission.fragment_class, func.count())
            .where(Submission.user_id == user_id, Submission.fragment_class.isnot(None))
            .group_by(Submission.fragment_class)
        )
        for cls, cnt in frag_r.all():
            by_fragment[cls or "unknown"] = cnt

        by_ai: dict[str, int] = {}
        ai_r = await self.session.execute(
            select(Submission.ai_result, func.count())
            .where(Submission.user_id == user_id, Submission.ai_result.isnot(None))
            .group_by(Submission.ai_result)
        )
        for res, cnt in ai_r.all():
            by_ai[res or "unknown"] = cnt

        pending_r = await self.session.execute(
            select(func.count())
            .select_from(Submission)
            .where(
                Submission.user_id == user_id,
                Submission.suspicious.is_(True),
                Submission.reviewed_by_expert.is_(False),
            )
        )
        pending = pending_r.scalar() or 0

        return StatisticsSummary(
            total_checks=total,
            by_fragment_class=by_fragment,
            by_ai_result=by_ai,
            pending_review=pending,
        )

    async def generate_report(self, user_id: uuid.UUID, data: ReportCreate) -> GeneratedReport:
        stats = await self.summary(user_id)
        by_category = _label_map(stats.by_fragment_class, _FRAGMENT_LABELS)
        by_verdict = _label_map(stats.by_ai_result, _AI_LABELS)
        body = (
            f"Всего проверок: {stats.total_checks}\n"
            f"На рассмотрении: {stats.pending_review}\n"
            f"По категориям: {by_category}\n"
            f"По результату: {by_verdict}"
        )
        report = GeneratedReport(
            user_id=user_id,
            title=data.title,
            body=body,
            data=stats.model_dump(),
        )
        self.session.add(report)
        await self.session.flush()
        return report

    async def get_report(self, report_id: uuid.UUID, user_id: uuid.UUID) -> GeneratedReport:
        result = await self.session.execute(
            select(GeneratedReport).where(
                GeneratedReport.id == report_id,
                GeneratedReport.user_id == user_id,
            )
        )
        report = result.scalar_one_or_none()
        if not report:
            raise NotFoundError()
        return report

    async def list_reports(self, user_id: uuid.UUID) -> list[GeneratedReport]:
        result = await self.session.execute(
            select(GeneratedReport)
            .where(GeneratedReport.user_id == user_id)
            .order_by(GeneratedReport.created_at.desc())
            .limit(50)
        )
        return list(result.scalars().all())

    async def export_csv(self, report_id: uuid.UUID, user_id: uuid.UUID) -> str:
        report = await self.get_report(report_id, user_id)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["metric", "value"])
        writer.writerow(["title", report.title])
        if report.data:
            for key, val in report.data.items():
                if isinstance(val, dict):
                    for k2, v2 in val.items():
                        writer.writerow([f"{key}.{k2}", v2])
                else:
                    writer.writerow([key, val])
        return output.getvalue()
