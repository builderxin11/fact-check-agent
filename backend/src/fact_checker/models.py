from enum import Enum
from uuid import UUID

from pydantic import BaseModel, Field


class VerifyStatus(str, Enum):
    SUPPORTED = "Supported"
    REFUTED = "Refuted"
    UNVERIFIED = "Unverified"


class VerifyOptions(BaseModel):
    max_claims: int = Field(default=10, ge=1, le=20)


class VerifyRequest(BaseModel):
    text: str = Field(..., min_length=10, max_length=5000)
    source_url: str | None = None
    options: VerifyOptions = Field(default_factory=VerifyOptions)


class Source(BaseModel):
    title: str
    url: str
    snippet: str = ""


class ClaimResult(BaseModel):
    id: UUID
    claim: str
    status: VerifyStatus
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    sources: list[Source] = []


class VerifySummary(BaseModel):
    total_claims: int
    supported: int
    refuted: int
    unverified: int


class VerifyResponse(BaseModel):
    id: UUID
    original_text: str
    source_url: str | None
    claims: list[ClaimResult]
    summary: VerifySummary
    processing_time_ms: int


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "0.1.0"
