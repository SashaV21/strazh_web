from fastapi import APIRouter, Depends

from rag.analyze.service import AnalyzeService
from rag.core.dependency import verify_internal_token
from strazh_contracts.rag import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/internal/v1", tags=["analyze"])

_service: AnalyzeService | None = None


def init_analyze_service(service: AnalyzeService) -> None:
    global _service
    _service = service


def get_analyze_service() -> AnalyzeService:
    if _service is None:
        return AnalyzeService()
    return _service


@router.post("/analyze", dependencies=[Depends(verify_internal_token)])
async def analyze(
    request: AnalyzeRequest,
    service: AnalyzeService = Depends(get_analyze_service),
) -> AnalyzeResponse:
    return await service.analyze(request)
