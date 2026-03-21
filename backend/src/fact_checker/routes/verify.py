import logging
import time
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from fact_checker.agent.graph import verification_graph
from fact_checker.models import (
    ClaimResult,
    HealthResponse,
    Source,
    VerifyRequest,
    VerifyResponse,
    VerifyStatus,
    VerifySummary,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse()


@router.post("/verify", response_model=VerifyResponse)
async def verify(request: VerifyRequest):
    start = time.time()

    try:
        result = await verification_graph.ainvoke(
            {
                "original_text": request.text,
                "source_url": request.source_url,
                "claims": [],
                "claim_results": [],
            }
        )
    except Exception as e:
        logger.exception("Verification pipeline failed")
        raise HTTPException(status_code=500, detail=f"Verification failed: {e}")

    # Convert graph output to API response
    claims = []
    for cr in result.get("claim_results", []):
        status_str = cr.get("status", "Unverified")
        try:
            status = VerifyStatus(status_str)
        except ValueError:
            status = VerifyStatus.UNVERIFIED

        sources = [
            Source(
                title=s.get("title", ""),
                url=s.get("url", ""),
                snippet=s.get("snippet", ""),
            )
            for s in cr.get("sources", [])
        ]

        claims.append(
            ClaimResult(
                id=uuid4(),
                claim=cr["claim"],
                status=status,
                confidence=cr.get("confidence", 0.0),
                reasoning=cr.get("reasoning", ""),
                sources=sources,
            )
        )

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
