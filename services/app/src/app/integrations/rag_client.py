import uuid

import httpx
from strazh_contracts.rag import AnalyzeRequest, AnalyzeResponse

from app.core.config import get_settings


class RagClient:
    def __init__(self) -> None:
        settings = get_settings().rag
        self._base_url = settings.base_url.rstrip("/")
        self._token = settings.internal_token
        self._timeout = settings.timeout_seconds

    async def analyze(self, question: str) -> AnalyzeResponse:
        payload = AnalyzeRequest(question=question)
        headers = {"X-Internal-Token": self._token}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(
                f"{self._base_url}/internal/v1/analyze",
                json=payload.model_dump(),
                headers=headers,
            )
            response.raise_for_status()
            return AnalyzeResponse.model_validate(response.json())

    async def warmup(self) -> None:
        async with httpx.AsyncClient(timeout=10) as client:
            await client.get(f"{self._base_url}/health")
