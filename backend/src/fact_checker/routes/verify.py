import time
from uuid import uuid4

from fastapi import APIRouter

from fact_checker.models import (
    ClaimResult,
    HealthResponse,
    Source,
    VerifyRequest,
    VerifyResponse,
    VerifyStatus,
    VerifySummary,
)

router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse()


@router.post("/verify", response_model=VerifyResponse)
async def verify(request: VerifyRequest):
    start = time.time()

    # Phase 2: Return mock data
    # Phase 3: Replace with LangGraph pipeline
    claims = [
        ClaimResult(
            id=uuid4(),
            claim="This is a sample extracted claim from the highlighted text.",
            status=VerifyStatus.SUPPORTED,
            confidence=0.92,
            reasoning="Multiple reliable sources confirm this information is accurate.",
            sources=[
                Source(
                    title="Wikipedia - Example Article",
                    url="https://en.wikipedia.org/wiki/Example",
                    snippet="This is a supporting excerpt from the source...",
                ),
            ],
        ),
        ClaimResult(
            id=uuid4(),
            claim="Another factual claim extracted for demonstration purposes.",
            status=VerifyStatus.REFUTED,
            confidence=0.87,
            reasoning="Available evidence contradicts this claim. The actual figure differs significantly.",
            sources=[
                Source(
                    title="Nature - Research Paper",
                    url="https://www.nature.com/articles/example",
                    snippet="According to the study, the correct value is...",
                ),
                Source(
                    title="Reuters Fact Check",
                    url="https://www.reuters.com/fact-check/example",
                    snippet="This claim has been rated as false by multiple...",
                ),
            ],
        ),
        ClaimResult(
            id=uuid4(),
            claim="A third claim that could not be verified with available data.",
            status=VerifyStatus.UNVERIFIED,
            confidence=0.45,
            reasoning="Insufficient evidence found to confirm or deny this claim.",
            sources=[],
        ),
    ]

    elapsed_ms = int((time.time() - start) * 1000)

    summary = VerifySummary(
        total_claims=len(claims),
        supported=sum(1 for c in claims if c.status == VerifyStatus.SUPPORTED),
        refuted=sum(1 for c in claims if c.status == VerifyStatus.REFUTED),
        unverified=sum(1 for c in claims if c.status == VerifyStatus.UNVERIFIED),
    )

    return VerifyResponse(
        id=uuid4(),
        original_text=request.text,
        source_url=request.source_url,
        claims=claims,
        summary=summary,
        processing_time_ms=elapsed_ms,
    )
