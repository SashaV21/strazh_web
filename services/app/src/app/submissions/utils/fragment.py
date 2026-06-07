from strazh_contracts.fragment import FragmentClass
from strazh_contracts.fragment_mapping import (
    derive_fragment_description,
    derive_task_name,
    map_to_fragment_class,
    resolve_report_tier,
)
from strazh_contracts.rag import AnalysisResult

from app.auth.models import User
from app.submissions.models import Submission


def apply_fragment_to_submission(
    submission: Submission,
    result: AnalysisResult,
    user: User | None = None,
    plan: str = "trial",
) -> None:
    grammar_ok = submission.grammar_ok if submission.grammar_ok is not None else True
    fragment = map_to_fragment_class(
        result,
        raw_content=submission.raw_content,
        grammar_ok=grammar_ok,
    )
    if fragment is not None:
        submission.fragment_class = fragment.value
        submission.task_name = derive_task_name(result, fragment)
        submission.fragment_description = derive_fragment_description(
            submission.ai_comment or "", fragment
        )
        if fragment in (FragmentClass.UNFINISHED, FragmentClass.NEEDS_EXPLANATION):
            submission.suspicious = True
    else:
        submission.fragment_class = None
        submission.task_name = None
        submission.fragment_description = None


def report_tier_for_user(user: User, plan: str) -> str:
    role_names = {r.name for r in user.roles}
    return resolve_report_tier(role_names, plan).value
