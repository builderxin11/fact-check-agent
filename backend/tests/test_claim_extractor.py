from unittest.mock import AsyncMock, patch

import pytest

from fact_checker.agent.nodes import extract_claims


@pytest.mark.anyio
async def test_extract_claims_parses_json():
    mock_response = AsyncMock()
    mock_response.content = '["The Earth is round.", "Water boils at 100°C."]'

    with patch("fact_checker.agent.nodes.get_extraction_llm") as mock_llm:
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

        result = await extract_claims(
            {"original_text": "Some text", "source_url": None, "claims": [], "claim_results": []}
        )

    assert result["claims"] == ["The Earth is round.", "Water boils at 100°C."]


@pytest.mark.anyio
async def test_extract_claims_handles_markdown_fences():
    mock_response = AsyncMock()
    mock_response.content = '```json\n["Claim one."]\n```'

    with patch("fact_checker.agent.nodes.get_extraction_llm") as mock_llm:
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

        result = await extract_claims(
            {"original_text": "Some text", "source_url": None, "claims": [], "claim_results": []}
        )

    assert result["claims"] == ["Claim one."]


@pytest.mark.anyio
async def test_extract_claims_returns_empty_on_invalid_json():
    mock_response = AsyncMock()
    mock_response.content = "This is not JSON"

    with patch("fact_checker.agent.nodes.get_extraction_llm") as mock_llm:
        mock_llm.return_value.ainvoke = AsyncMock(return_value=mock_response)

        result = await extract_claims(
            {"original_text": "Some text", "source_url": None, "claims": [], "claim_results": []}
        )

    assert result["claims"] == []
