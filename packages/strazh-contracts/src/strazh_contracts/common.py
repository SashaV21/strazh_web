from enum import StrEnum

from pydantic import BaseModel


class AnalysisStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class ErrorEnvelope(BaseModel):
    code: str
    message: str
