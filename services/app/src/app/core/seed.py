import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import Permission, Role, User, RolesPermissions, UsersRoles
from app.auth.schemas import UserCreate
from app.auth.service import AuthService
from app.billing.models import UserSubscription
from app.core.config import get_settings
from app.core.utils.utc_now import utc_now


PERMISSIONS = [
    ("user:read", "Read users", "Просмотр пользователей"),
    ("user:update", "Update users", "Изменение пользователей"),
    ("user:delete", "Delete users", "Удаление пользователей"),
    ("user:manage_roles", "Manage roles", "Управление ролями"),
    ("role:read", "Read roles", "Просмотр ролей"),
    ("submission:review", "Review submissions", "Экспертная проверка заявок"),
    ("assistant:use", "Use assistant", "Использование помощника"),
    ("review:list", "Review list access", "Список к рассмотрению"),
    ("blog:read", "Read blog", "Чтение блога"),
    ("kb:read", "Read knowledge base", "База знаний"),
    ("stats:read", "Read statistics", "Статистика"),
    ("report:export", "Export reports", "Экспорт отчётов"),
    ("content:manage", "Manage content", "Управление контентом"),
]

ROLES = {
    "reader": ["assistant:use"],
    "trial_user": ["assistant:use"],
    "expert": ["submission:review", "assistant:use", "review:list"],
    "lawyer": [
        "assistant:use",
        "submission:review",
        "review:list",
        "blog:read",
        "kb:read",
        "stats:read",
        "report:export",
    ],
    "lawyer_reviewer": [
        "assistant:use",
        "review:list",
        "blog:read",
        "content:manage",
    ],
    "admin": [p[0] for p in PERMISSIONS],
}


async def seed_database(session: AsyncSession) -> None:
    settings = get_settings()
    perm_map: dict[str, Permission] = {}

    for inner, outer, desc in PERMISSIONS:
        result = await session.execute(
            select(Permission).where(Permission.inner_name == inner)
        )
        perm = result.scalar_one_or_none()
        if not perm:
            perm = Permission(inner_name=inner, outer_name=outer, description=desc)
            session.add(perm)
        perm_map[inner] = perm
    await session.flush()

    role_map: dict[str, Role] = {}
    for role_name, perm_names in ROLES.items():
        result = await session.execute(select(Role).where(Role.name == role_name))
        role = result.scalar_one_or_none()
        if not role:
            role = Role(name=role_name, description=role_name)
            session.add(role)
            await session.flush()

        for perm_name in perm_names:
            if perm_name not in perm_map:
                continue
            link = await session.execute(
                select(RolesPermissions).where(
                    RolesPermissions.role_id == role.id,
                    RolesPermissions.permission_id == perm_map[perm_name].id,
                )
            )
            if link.scalar_one_or_none() is None:
                session.add(
                    RolesPermissions(
                        role_id=role.id, permission_id=perm_map[perm_name].id
                    )
                )
        role_map[role_name] = role
    await session.flush()

    auth = AuthService(session)
    admin_user = await _ensure_user(
        auth,
        settings.superadmin.username,
        settings.superadmin.email,
        settings.superadmin.password,
        role_map["admin"],
        verify_email=True,
    )
    await _ensure_subscription(session, admin_user.id, "pro", trial_limit=999)

    demo_user = await _ensure_user(
        auth,
        settings.demo_user.username,
        settings.demo_user.email,
        settings.demo_user.password,
        role_map.get("lawyer") or role_map["reader"],
        verify_email=True,
    )
    await _ensure_subscription(session, demo_user.id, "pro", trial_limit=999)
    await _seed_content(session)


async def _seed_content(session: AsyncSession) -> None:
    from app.blog.models import BlogPost
    from app.knowledge.models import PracticeItem

    posts = [
        ("Реклама и ФЗ-38: что проверять", "reklama-fz38", "Краткий обзор требований к рекламным материалам."),
        ("Кейсы недостоверной рекламы", "keisy-nedostovernaya", "Разбор типичных нарушений в текстах объявлений."),
    ]
    for title, slug, body in posts:
        exists = await session.execute(select(BlogPost).where(BlogPost.slug == slug))
        if exists.scalar_one_or_none():
            continue
        session.add(BlogPost(title=title, slug=slug, body=body, published=True))

    practices = [
        ("Запрет дискриминации в жилье", "Судебная практика", "Отказ по национальному признаку в объявлении о сдаче жилья."),
        ("Недостоверные скидки", "Роспотребнадзор", "Примеры штрафов за ложные акции и проценты скидок."),
    ]
    for title, category, summary in practices:
        exists = await session.execute(
            select(PracticeItem).where(PracticeItem.title == title)
        )
        if exists.scalar_one_or_none():
            continue
        session.add(PracticeItem(title=title, category=category, summary=summary))
    await session.flush()


async def _ensure_user(
    auth: AuthService,
    username: str,
    email: str,
    password: str,
    role: Role,
    verify_email: bool = False,
) -> User:
    result = await auth.session.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if user:
        if verify_email and not user.email_verified_at:
            user.email_verified_at = utc_now()
        link = await auth.session.execute(
            select(UsersRoles).where(
                UsersRoles.user_id == user.id, UsersRoles.role_id == role.id
            )
        )
        if link.scalar_one_or_none() is None:
            auth.session.add(UsersRoles(user_id=user.id, role_id=role.id))
        return user

    user = await auth.register(
        UserCreate(username=username, email=email, password=password),
        default_role_name=role.name,
    )
    if verify_email:
        user.email_verified_at = utc_now()
    link = await auth.session.execute(
        select(UsersRoles).where(
            UsersRoles.user_id == user.id, UsersRoles.role_id == role.id
        )
    )
    if link.scalar_one_or_none() is None:
        auth.session.add(UsersRoles(user_id=user.id, role_id=role.id))
    return user


async def _ensure_subscription(
    session: AsyncSession,
    user_id: uuid.UUID,
    plan: str,
    trial_limit: int = 5,
) -> None:
    result = await session.execute(
        select(UserSubscription).where(UserSubscription.user_id == user_id)
    )
    if result.scalar_one_or_none():
        return
    session.add(
        UserSubscription(
            user_id=user_id,
            plan=plan,
            trial_checks_used=0,
            trial_checks_limit=trial_limit,
            starts_at=utc_now(),
        )
    )
