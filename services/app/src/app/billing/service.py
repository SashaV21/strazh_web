import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import Role, UsersRoles
from app.billing.models import UserSubscription
from app.core.exceptions import TrialExhaustedError
from app.core.utils.utc_now import utc_now
from strazh_contracts.fragment import SubscriptionPlan

PLAN_ROLE_MAP = {
    SubscriptionPlan.TRIAL.value: "trial_user",
    SubscriptionPlan.BASIC.value: "reader",
    SubscriptionPlan.PRO.value: "lawyer",
}
TARIFF_ROLE_NAMES = {"trial_user", "reader", "lawyer"}


class BillingService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_subscription(self, user_id: uuid.UUID) -> UserSubscription | None:
        result = await self.session.execute(
            select(UserSubscription).where(UserSubscription.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def ensure_subscription(self, user_id: uuid.UUID) -> UserSubscription:
        sub = await self.get_subscription(user_id)
        if sub:
            await self._sync_role_with_plan(user_id, sub.plan)
            return sub
        sub = UserSubscription(
            user_id=user_id,
            plan=SubscriptionPlan.TRIAL.value,
            trial_checks_used=0,
            trial_checks_limit=5,
            starts_at=utc_now(),
        )
        self.session.add(sub)
        await self.session.flush()
        return sub

    async def check_trial_allowed(self, user_id: uuid.UUID) -> UserSubscription:
        sub = await self.ensure_subscription(user_id)
        if sub.plan != SubscriptionPlan.TRIAL.value:
            return sub
        if sub.trial_checks_used >= sub.trial_checks_limit:
            raise TrialExhaustedError()
        return sub

    async def increment_trial_usage(self, user_id: uuid.UUID) -> None:
        sub = await self.ensure_subscription(user_id)
        if sub.plan == SubscriptionPlan.TRIAL.value:
            sub.trial_checks_used += 1
            await self.session.flush()

    async def select_plan(self, user_id: uuid.UUID, plan: str) -> UserSubscription:
        return await self.admin_set_plan(user_id, plan, reset_trial_checks=False)

    async def admin_set_plan(
        self,
        user_id: uuid.UUID,
        plan: str,
        *,
        reset_trial_checks: bool = False,
    ) -> UserSubscription:
        sub = await self.get_subscription(user_id)
        if not sub:
            sub = UserSubscription(
                user_id=user_id,
                plan=SubscriptionPlan.TRIAL.value,
                trial_checks_used=0,
                trial_checks_limit=5,
                starts_at=utc_now(),
            )
            self.session.add(sub)
            await self.session.flush()
        sub.plan = plan
        if plan == SubscriptionPlan.TRIAL.value:
            sub.trial_checks_limit = 5
            if reset_trial_checks:
                sub.trial_checks_used = 0
        elif plan in (SubscriptionPlan.BASIC.value, SubscriptionPlan.PRO.value):
            sub.trial_checks_limit = 999
        await self._sync_role_with_plan(user_id, plan)
        sub.starts_at = utc_now()
        await self.session.flush()
        return sub

    async def _sync_role_with_plan(self, user_id: uuid.UUID, plan: str) -> None:
        target_role_name = PLAN_ROLE_MAP.get(plan)
        if not target_role_name:
            return

        role_names_result = await self.session.execute(
            select(Role.name)
            .join(UsersRoles, UsersRoles.role_id == Role.id)
            .where(UsersRoles.user_id == user_id)
        )
        role_names = set(role_names_result.scalars().all())
        if "admin" in role_names:
            return

        result = await self.session.execute(
            select(Role).where(Role.name.in_(TARIFF_ROLE_NAMES | {target_role_name}))
        )
        roles = {role.name: role for role in result.scalars().all()}
        target_role = roles.get(target_role_name)
        if not target_role:
            return

        role_ids_to_remove = [
            role.id
            for role_name, role in roles.items()
            if role_name in TARIFF_ROLE_NAMES and role_name != target_role_name
        ]
        if role_ids_to_remove:
            await self.session.execute(
                delete(UsersRoles).where(
                    UsersRoles.user_id == user_id,
                    UsersRoles.role_id.in_(role_ids_to_remove),
                )
            )

        existing = await self.session.execute(
            select(UsersRoles).where(
                UsersRoles.user_id == user_id,
                UsersRoles.role_id == target_role.id,
            )
        )
        if existing.scalar_one_or_none() is None:
            self.session.add(UsersRoles(user_id=user_id, role_id=target_role.id))

    @staticmethod
    def is_trial_plan(plan: str) -> bool:
        return plan == SubscriptionPlan.TRIAL.value

    def has_check_limit(self, sub: UserSubscription) -> bool:
        return self.is_trial_plan(sub.plan)

    def trial_remaining(self, sub: UserSubscription) -> int | None:
        if not self.has_check_limit(sub):
            return None
        return max(0, sub.trial_checks_limit - sub.trial_checks_used)

    def subscription_me_payload(self, sub: UserSubscription) -> dict:
        limited = self.has_check_limit(sub)
        return {
            "plan": sub.plan,
            "unlimited_checks": not limited,
            "trial_checks_used": sub.trial_checks_used if limited else 0,
            "trial_checks_limit": sub.trial_checks_limit if limited else None,
            "trial_remaining": self.trial_remaining(sub),
        }
