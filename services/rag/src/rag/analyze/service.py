import asyncio
import hashlib
import json
import logging

import redis.asyncio as redis
from strazh_contracts.analysis_parser import parse_structured_answer
from strazh_contracts.rag import AnalyzeRequest, AnalyzeResponse, LawSource

from rag.analyze.utils.generator import RagPipeline
from rag.analyze.utils.law_linker import LawLinker
from rag.core.config import get_settings

logger = logging.getLogger(__name__)


class AnalyzeService:
    def __init__(self) -> None:
        self.pipeline = RagPipeline()
        self.linker = LawLinker()
        self._redis: redis.Redis | None = None

    async def _get_redis(self) -> redis.Redis:
        if self._redis is None:
            self._redis = redis.from_url(
                get_settings().redis_url, decode_responses=True
            )
        return self._redis

    @staticmethod
    def _cache_key(question: str) -> str:
        normalized = " ".join(question.split()).lower()
        digest = hashlib.sha256(normalized.encode()).hexdigest()
        return f"rag:analyze:{digest}"

    def _build_structured(self, answer: str, laws: list[str]):
        return parse_structured_answer(
            answer,
            laws_found=laws,
            find_link=self.linker.find_link,
        )

    async def analyze(self, request: AnalyzeRequest) -> AnalyzeResponse:
        cache_key = self._cache_key(request.question)
        try:
            client = await self._get_redis()
            cached = await client.get(cache_key)
            if cached:
                return AnalyzeResponse.model_validate(json.loads(cached))
        except Exception as exc:
            logger.warning("Redis cache read failed: %s", exc)

        answer, docs = await asyncio.to_thread(self.pipeline.invoke, request.question)
        laws = self.linker.extract_laws(answer)
        structured = self._build_structured(answer, laws)
        sources = [
            LawSource(
                page_content=doc.page_content[:500],
                metadata=dict(doc.metadata or {}),
            )
            for doc in docs[: get_settings().top_k]
        ]
        response = AnalyzeResponse(
            answer=answer,
            structured=structured,
            sources=sources,
            laws_found=laws or [law.title for law in structured.laws],
        )

        try:
            client = await self._get_redis()
            await client.setex(
                cache_key,
                get_settings().cache_ttl_seconds,
                response.model_dump_json(),
            )
        except Exception as exc:
            logger.warning("Redis cache write failed: %s", exc)

        return response

    async def warmup(self) -> None:
        await asyncio.to_thread(self.pipeline.retriever.invoke, "warmup")
