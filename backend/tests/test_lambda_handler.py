import asyncio
import json
from unittest.mock import AsyncMock, patch

import pytest

from fact_checker.lambda_handler import handler


@pytest.fixture(autouse=True)
def _ensure_event_loop():
    """Ensure an event loop exists for Mangum (sync handler needs one)."""
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())


def make_apigw_event(method, path, body=None):
    """Create a minimal API Gateway v2 (HTTP API) event."""
    event = {
        "version": "2.0",
        "requestContext": {
            "accountId": "123456789012",
            "apiId": "test",
            "domainName": "test.execute-api.us-east-1.amazonaws.com",
            "domainPrefix": "test",
            "http": {
                "method": method,
                "path": path,
                "protocol": "HTTP/1.1",
                "sourceIp": "127.0.0.1",
                "userAgent": "test-agent",
            },
            "requestId": "test-id",
            "routeKey": "$default",
            "stage": "$default",
            "time": "01/Jan/2024:00:00:00 +0000",
            "timeEpoch": 1704067200000,
        },
        "rawPath": path,
        "rawQueryString": "",
        "headers": {"content-type": "application/json"},
        "isBase64Encoded": False,
    }
    if body is not None:
        event["body"] = json.dumps(body)
    return event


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
            "sources": [],
        },
    ],
}


def test_lambda_health():
    event = make_apigw_event("GET", "/api/v1/health")
    response = handler(event, None)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert body["status"] == "ok"


def test_lambda_verify():
    with patch(
        "fact_checker.routes.verify.verification_graph.ainvoke",
        new_callable=AsyncMock,
        return_value=MOCK_GRAPH_RESULT,
    ):
        event = make_apigw_event(
            "POST",
            "/api/v1/verify",
            body={"text": "The Earth orbits the Sun at 93 million miles."},
        )
        response = handler(event, None)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])
    assert len(body["claims"]) == 1
    assert body["claims"][0]["status"] == "Supported"


def test_lambda_verify_validation_error():
    event = make_apigw_event("POST", "/api/v1/verify", body={"text": "short"})
    response = handler(event, None)

    assert response["statusCode"] == 422
