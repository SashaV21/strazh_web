import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from rag.analyze.routes import init_analyze_service, router as analyze_router
from rag.analyze.service import AnalyzeService

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    service = AnalyzeService()
    init_analyze_service(service)
    try:
        await service.warmup()
        logger.info("RAG pipeline warmed up")
    except Exception as exc:
        logger.warning("RAG warmup failed (Chroma/Ollama may be unavailable): %s", exc)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Strazh RAG API", lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    app.include_router(analyze_router)
    return app


app = create_app()
