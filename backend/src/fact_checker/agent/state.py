from typing import Annotated, TypedDict

from operator import add


class ClaimVerification(TypedDict):
    claim: str
    status: str
    confidence: float
    reasoning: str
    sources: list[dict]


class VerificationState(TypedDict):
    """Main graph state."""

    original_text: str
    source_url: str | None
    claims: list[str]
    claim_results: Annotated[list[ClaimVerification], add]


class SingleClaimState(TypedDict):
    """State for processing a single claim in the fan-out subgraph."""

    claim: str
    search_results: list[dict]
    verification: ClaimVerification | None
