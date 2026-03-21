import json

from langgraph.types import Send

from fact_checker.agent.prompts import (
    CLAIM_EXTRACTION_SYSTEM,
    CLAIM_EXTRACTION_USER,
    VERIFICATION_SYSTEM,
    VERIFICATION_USER,
)
from fact_checker.agent.state import ClaimVerification, SingleClaimState, VerificationState
from fact_checker.services.llm import get_extraction_llm, get_verification_llm
from fact_checker.services.search import search_web


def _parse_json(text: str):
    """Strip markdown fences and parse JSON."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        # Remove opening fence (with optional language tag)
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    return json.loads(cleaned.strip())


async def extract_claims(state: VerificationState) -> dict:
    """Node: Extract verifiable claims from text using a fast LLM."""
    llm = get_extraction_llm()

    messages = [
        ("system", CLAIM_EXTRACTION_SYSTEM),
        ("human", CLAIM_EXTRACTION_USER.format(text=state["original_text"])),
    ]

    response = await llm.ainvoke(messages)

    try:
        claims = _parse_json(response.content)
        if not isinstance(claims, list):
            claims = []
    except (json.JSONDecodeError, ValueError):
        claims = []

    return {"claims": claims}


def fan_out_claims(state: VerificationState) -> list[Send]:
    """Conditional edge: Fan out to process each claim in parallel."""
    return [
        Send("process_single_claim", {"claim": claim, "search_results": [], "verification": None})
        for claim in state["claims"]
    ]


async def process_single_claim(state: SingleClaimState) -> dict:
    """Subgraph node: Search + verify a single claim."""
    claim = state["claim"]

    # Step 1: Search for evidence
    search_results = search_web(claim)

    # Step 2: Format evidence for the verifier
    if search_results:
        evidence_parts = []
        for i, result in enumerate(search_results, 1):
            title = result.get("title", "Unknown")
            url = result.get("url", "")
            content = result.get("content", "")
            evidence_parts.append(f"[{i}] {title}\nURL: {url}\n{content}")
        evidence = "\n\n".join(evidence_parts)
    else:
        evidence = "No evidence found."

    # Step 3: Verify the claim against evidence
    llm = get_verification_llm()
    messages = [
        ("system", VERIFICATION_SYSTEM),
        ("human", VERIFICATION_USER.format(claim=claim, evidence=evidence)),
    ]

    response = await llm.ainvoke(messages)

    try:
        result = _parse_json(response.content)
    except (json.JSONDecodeError, ValueError):
        result = {
            "status": "Unverified",
            "confidence": 0.0,
            "reasoning": "Failed to parse verification result.",
        }

    # Build sources list from search results
    sources = [
        {
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", "")[:200],
        }
        for r in search_results
    ]

    verification = ClaimVerification(
        claim=claim,
        status=result.get("status", "Unverified"),
        confidence=result.get("confidence", 0.0),
        reasoning=result.get("reasoning", ""),
        sources=sources,
    )

    return {"claim_results": [verification]}
