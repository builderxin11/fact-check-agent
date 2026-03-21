import pytest


@pytest.mark.anyio
async def test_health(client):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"


@pytest.mark.anyio
async def test_verify_returns_valid_response(client):
    resp = await client.post(
        "/api/v1/verify",
        json={"text": "The Earth orbits the Sun at an average distance of 93 million miles."},
    )
    assert resp.status_code == 200
    data = resp.json()

    assert "id" in data
    assert data["original_text"].startswith("The Earth")
    assert len(data["claims"]) == 3
    assert data["summary"]["total_claims"] == 3
    assert data["summary"]["supported"] == 1
    assert data["summary"]["refuted"] == 1
    assert data["summary"]["unverified"] == 1

    # Check claim structure
    claim = data["claims"][0]
    assert "id" in claim
    assert "claim" in claim
    assert claim["status"] in ["Supported", "Refuted", "Unverified"]
    assert 0.0 <= claim["confidence"] <= 1.0
    assert "reasoning" in claim
    assert isinstance(claim["sources"], list)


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
