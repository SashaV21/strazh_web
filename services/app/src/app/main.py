import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.activity import models as activity_models  # noqa: F401
from app.auth import models as auth_models  # noqa: F401
from app.billing import models as billing_models  # noqa: F401
from app.core.config import get_settings
from app.core.db import BaseDbModel, SessionLocal, engine
from app.core.seed import seed_database
from app.core.setup import mw_add_exception_handlers, mw_include_routers
from app.submissions import models as submission_models  # noqa: F401
from app.blog import models as blog_models  # noqa: F401
from app.knowledge import models as knowledge_models  # noqa: F401
from app.statistics import models as statistics_models  # noqa: F401

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text("CREATE SCHEMA IF NOT EXISTS auth"))
        await conn.execute(text("CREATE SCHEMA IF NOT EXISTS strazh"))
        await conn.run_sync(BaseDbModel.metadata.create_all)

    async with SessionLocal() as session:
        await seed_database(session)
        await session.commit()

    logger.info("App started (profile=%s)", get_settings().app.deploy_profile)
    yield


def create_app() -> FastAPI:
    from fastapi.middleware.cors import CORSMiddleware

    app = FastAPI(title="Strazh API", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    mw_add_exception_handlers(app)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "profile": get_settings().app.deploy_profile}

    mw_include_routers(app)
    return app


app = create_app()
