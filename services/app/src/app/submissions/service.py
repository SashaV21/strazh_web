import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from strazh_contracts.rag import AnalysisResult

from app.activity.service import ActivityService
from app.auth.models import User
from app.billing.service import BillingService
from app.core.config import get_settings
from app.core.exceptions import (
    InvalidSubmissionContentError,
    SubmissionNotFoundError,
)
from app.core.pagination import PaginationParams
from app.integrations.rag_client import RagClient
from app.submissions.models import Submission
from app.submissions.repository import SubmissionRepository
from app.submissions.schemas import SubmissionReviewUpdate
from app.submissions.utils.classifier import (
    apply_structured_to_submission,
    parse_ai_response,
)
from app.submissions.utils.fallback_analysis import fallback_analyze
from app.submissions.utils.fragment import apply_fragment_to_submission, report_tier_for_user
from app.submissions.utils.grammar import check_grammar
from strazh_contracts.rag import StructuredAnalysis
from app.submissions.utils.ocr import (
    detect_content_type,
    extract_text_from_bytes,
)
from strazh_contracts.common import AnalysisStatus

logger = logging.getLogger(__name__)


class SubmissionService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = SubmissionRepository(session)
        self.rag = RagClient()
        self.billing = BillingService(session)
        self.activity = ActivityService(session)

    async def create_from_text(self, user: User, text: str) -> Submission:
        await self.billing.check_trial_allowed(user.id)
        text = text.strip()
        if not text:
            raise InvalidSubmissionContentError("Text is empty")

        grammar_ok, grammar_issues = check_grammar(text)
        submission = Submission(
            user_id=user.id,
            content_type="text",
            raw_content=text,
            analysis_status=AnalysisStatus.PENDING,
            grammar_ok=grammar_ok,
            grammar_issues=grammar_issues or None,
        )
        self.session.add(submission)
        await self.session.flush()
        await self.billing.increment_trial_usage(user.id)
        return submission

    async def create_from_file(
        self, user: User, filename: str, file_bytes: bytes
    ) -> Submission:
        await self.billing.check_trial_allowed(user.id)
        content_type = detect_content_type(filename)
        raw_content = extract_text_from_bytes(content_type, file_bytes)
        if not raw_content:
            raise InvalidSubmissionContentError("Could not extract text from file")

        grammar_ok, grammar_issues = check_grammar(raw_content)
        submission = Submission(
            user_id=user.id,
            content_type=content_type,
            raw_content=raw_content,
            analysis_status=AnalysisStatus.PENDING,
            grammar_ok=grammar_ok,
            grammar_issues=grammar_issues or None,
        )
        self.session.add(submission)
        await self.session.flush()
        await self.billing.increment_trial_usage(user.id)
        return submission

    async def get_by_id(self, submission_id: uuid.UUID) -> Submission:
        submission = await self.repo.get_by_id(submission_id)
        if not submission:
            raise SubmissionNotFoundError()
        return submission

    async def get_for_user(
        self, submission_id: uuid.UUID, user_id: uuid.UUID
    ) -> Submission:
        submission = await self.repo.get_by_id_for_user(submission_id, user_id)
        if not submission:
            raise SubmissionNotFoundError()
        return submission

    async def list_for_user(
        self,
        user_id: uuid.UUID,
        pagination: PaginationParams,
        status: str | None = None,
    ) -> tuple[list[Submission], int]:
        if status == "pending_review":
            return await self.repo.get_pending_for_user(user_id, pagination)
        return await self.repo.get_all_for_user(user_id, pagination)

    async def count_pending_for_user(self, user_id: uuid.UUID) -> int:
        return await self.repo.count_pending_for_user(user_id)

    async def list_review_queue(
        self,
        pagination: PaginationParams,
        result: str | None = None,
    ) -> tuple[list[Submission], int]:
        return await self.repo.get_review_queue(pagination, result=result)

    async def run_analysis(self, submission_id: uuid.UUID) -> None:
        submission = await self.repo.get_by_id(submission_id)
        if not submission or not submission.raw_content:
            return

        submission.analysis_status = AnalysisStatus.PROCESSING
        await self.session.commit()

        try:
            structured = await self._run_rag_analysis(submission.raw_content)
            submission.ai_response = structured.raw_answer
            apply_structured_to_submission(submission, structured)

            result = AnalysisResult(submission.ai_result or AnalysisResult.UNKNOWN.value)
            sub = await self.billing.get_subscription(submission.user_id)
            plan = sub.plan if sub else "trial"
            apply_fragment_to_submission(submission, result, plan=plan)
            submission.analysis_status = AnalysisStatus.DONE

            await self.activity.log(
                submission.user_id,
                "assistant_check",
                submission_id=submission.id,
                metadata={
                    "fragment_class": submission.fragment_class,
                    "ai_result": submission.ai_result,
                },
            )
        except Exception as exc:
            logger.exception("Analysis failed for submission %s: %s", submission_id, exc)
            if get_settings().rag.fallback_on_error:
                await self._apply_fallback_analysis(submission)
            else:
                submission.analysis_status = AnalysisStatus.FAILED
                submission.suspicious = True
                submission.ai_result = AnalysisResult.UNKNOWN.value
                submission.fragment_class = "needs_explanation"
                submission.task_name = "Повторить проверку"
                submission.ai_comment = None
                submission.ai_laws = None
                submission.ai_response = (
                    "Не удалось выполнить автоматический анализ. "
                    "Фрагмент направлен на рассмотрение."
                )
                submission.ai_confidence = 0.0

        await self.session.commit()

    async def retry_analysis(self, submission_id: uuid.UUID, user_id: uuid.UUID) -> Submission:
        await self.billing.check_trial_allowed(user_id)
        submission = await self.get_for_user(submission_id, user_id)
        if submission.analysis_status not in (
            AnalysisStatus.FAILED,
            AnalysisStatus.DONE,
        ):
            return submission
        submission.analysis_status = AnalysisStatus.PENDING
        await self.billing.increment_trial_usage(user_id)
        await self.session.flush()
        return submission

    async def review_submission(
        self, submission_id: uuid.UUID, data: SubmissionReviewUpdate
    ) -> Submission:
        submission = await self.repo.get_by_id(submission_id)
        if not submission:
            raise SubmissionNotFoundError()

        submission.final_response = data.final_response
        submission.reviewed_by_expert = True
        if data.suspicious is not None:
            submission.suspicious = data.suspicious
        if data.template_data is not None:
            submission.template_data = data.template_data
        await self.session.flush()
        return submission

    async def get_report_tier(self, user: User) -> str:
        sub = await self.billing.ensure_subscription(user.id)
        return report_tier_for_user(user, sub.plan)

    async def _run_rag_analysis(self, text: str) -> StructuredAnalysis:
        response = await self.rag.analyze(text)
        if response.structured:
            return response.structured
        return parse_ai_response(response.answer, laws_found=response.laws_found)

    async def _apply_fallback_analysis(self, submission: Submission) -> None:
        structured = fallback_analyze(submission.raw_content or "")
        submission.ai_response = structured.raw_answer + "\n[резервный анализ: LLM недоступен]"
        apply_structured_to_submission(submission, structured)
        result = AnalysisResult(submission.ai_result or AnalysisResult.UNKNOWN.value)
        sub = await self.billing.get_subscription(submission.user_id)
        plan = sub.plan if sub else "trial"
        apply_fragment_to_submission(submission, result, plan=plan)
        submission.analysis_status = AnalysisStatus.DONE
        await self.activity.log(
            submission.user_id,
            "assistant_check_fallback",
            submission_id=submission.id,
            metadata={"ai_result": submission.ai_result},
        )

    @staticmethod
    def should_use_arq() -> bool:
        return get_settings().use_arq_worker
