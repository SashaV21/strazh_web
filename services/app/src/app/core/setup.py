from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.exceptions import AppException


def mw_add_exception_handlers(app: FastAPI) -> FastAPI:
    @app.exception_handler(AppException)
    async def app_exception_handler(request, exc: AppException):
        return JSONResponse(
            status_code=exc.status,
            content={"code": exc.code, "message": exc.details["message"]},
        )

    return app


def mw_include_routers(app: FastAPI) -> FastAPI:
    from app.admin.users import router as admin_users_router
    from app.auth.routes import router as auth_router
    from app.blog.routes import admin_router as blog_admin_router
    from app.blog.routes import router as blog_router
    from app.billing.routes import router as billing_router
    from app.knowledge.routes import admin_router as kb_admin_router
    from app.knowledge.routes import router as knowledge_router
    from app.statistics.routes import router as statistics_router
    from app.submissions.routes import admin_router, review_router, router as submissions_router

    prefix = get_settings().app.api_prefix
    app.include_router(auth_router, prefix=prefix)
    app.include_router(billing_router, prefix=prefix)
    app.include_router(knowledge_router, prefix=prefix)
    app.include_router(kb_admin_router, prefix=prefix)
    app.include_router(blog_router, prefix=prefix)
    app.include_router(blog_admin_router, prefix=prefix)
    app.include_router(statistics_router, prefix=prefix)
    app.include_router(submissions_router, prefix=prefix)
    app.include_router(review_router, prefix=prefix)
    app.include_router(admin_router, prefix=prefix)
    app.include_router(admin_users_router, prefix=prefix)
    return app
