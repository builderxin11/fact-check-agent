from unittest.mock import AsyncMock, patch

import pytest

from fact_checker.agent.nodes import process_single_claim


@pytest.mark.anyio
async def test_process_single_claim_supported():
    mock_search_results = [
        {"title": "Source 1", "url": "https://example.com", "content": "Confirmed evidence"},
    ]

    mock_llm_response = AsyncMock()
    mock_llm_response.content = (
        '{"status": "Supported", "confidence": 0.95, "reasoning": "Evidence confirms the claim."}'
    )

    with (
        patch("fact_checker.agent.nodes.search_web", return_value=mock_search_results),
        patch("fact_checker.agent.nodes.get_verification_llm") as mock_llm,
    ):
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_llm_response)

        result = await process_single_claim(
            {"claim": "The sky is blue.", "search_results": [], "verification": None}
        )

    claim_results = result["claim_results"]
    assert len(claim_results) == 1
    assert claim_results[0]["status"] == "Supported"
    assert claim_results[0]["confidence"] == 0.95
    assert len(claim_results[0]["sources"]) == 1


@pytest.mark.anyio
async def test_process_single_claim_fallback_on_bad_json():
    with (
        patch("fact_checker.agent.nodes.search_web", return_value=[]),
        patch("fact_checker.agent.nodes.get_verification_llm") as mock_llm,
    ):
        mock_response = AsyncMock()
        mock_response.content = "Invalid JSON response"
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

        result = await process_single_claim(
            {"claim": "Some claim.", "search_results": [], "verification": None}
        )

    claim_results = result["claim_results"]
    assert claim_results[0]["status"] == "Unverified"
    assert claim_results[0]["confidence"] == 0.0
