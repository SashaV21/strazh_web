import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from strazh_contracts.fragment import SubscriptionPlan


class SubscriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    plan: str
    unlimited_checks: bool = False
    trial_checks_used: int = 0
    trial_checks_limit: int | None = None
    trial_remaining: int | None = None
    starts_at: datetime
    ends_at: datetime | None = None


class SelectPlanRequest(BaseModel):
    plan: SubscriptionPlan = Field(description="trial, basic, or pro")
