from enum import StrEnum


class FragmentClass(StrEnum):
    BAD = "bad"
    UNFINISHED = "unfinished"
    NEEDS_EXPLANATION = "needs_explanation"


class SubscriptionPlan(StrEnum):
    TRIAL = "trial"
    BASIC = "basic"
    PRO = "pro"


class ReportTier(StrEnum):
    BRIEF = "brief"
    EXTENDED = "extended"
