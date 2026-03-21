from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.anyio
async def test_health(client):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"


MOCK_GRAPH_RESULT = {
    "original_text": "Test text",
    "source_url": None,
    "claims": ["Claim A"],
    "claim_results": [
        {
            "claim": "Claim A",
            "status": "Supported",
            "confidence": 0.9,
            "reasoning": "Confirmed.",
            "sources": [
                {"title": "Source", "url": "https://example.com", "snippet": "Evidence"},
            ],
        },
    ],
}


@pytest.mark.anyio
async def test_verify_returns_valid_response(client):
    with patch(
        "fact_checker.routes.verify.verification_graph.ainvoke",
        new_callable=AsyncMock,
        return_value=MOCK_GRAPH_RESULT,
    ):
        resp = await client.post(
            "/api/v1/verify",
            json={"text": "The Earth orbits the Sun at an average distance of 93 million miles."},
        )

    assert resp.status_code == 200
    data = resp.json()

    assert "id" in data
    assert data["original_text"].startswith("The Earth")
    assert len(data["claims"]) == 1
    assert data["summary"]["total_claims"] == 1
    assert data["summary"]["supported"] == 1

    claim = data["claims"][0]
    assert "id" in claim
    assert claim["status"] == "Supported"
    assert 0.0 <= claim["confidence"] <= 1.0
    assert "reasoning" in claim
    assert isinstance(claim["sources"], list)
    assert len(claim["sources"]) == 1


@pytest.mark.anyio
async def test_verify_rejects_short_text(client):
    resp = await client.post("/api/v1/verify", json={"text": "short"})
    assert resp.status_code == 422


@pytest.mark.anyio
async def test_verify_rejects_missing_text(client):
    resp = await client.post("/api/v1/verify", json={})
    assert resp.status_code == 422


@pytest.mark.anyio
async def test_verify_with_source_url(client):
    with patch(
        "fact_checker.routes.verify.verification_graph.ainvoke",
        new_callable=AsyncMock,
        return_value=MOCK_GRAPH_RESULT,
    ):
        resp = await client.post(
            "/api/v1/verify",
            json={
                "text": "Python was created by Guido van Rossum and first released in 1991.",
                "source_url": "https://example.com/article",
            },
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["source_url"] == "https://example.com/article"


@pytest.mark.anyio
async def test_verify_returns_500_on_pipeline_error(client):
    with patch(
        "fact_checker.routes.verify.verification_graph.ainvoke",
        new_callable=AsyncMock,
        side_effect=Exception("LLM timeout"),
    ):
        resp = await client.post(
            "/api/v1/verify",
            json={"text": "Some text that needs verification here."},
        )

    assert resp.status_code == 500
