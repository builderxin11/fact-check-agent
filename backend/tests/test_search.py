from unittest.mock import MagicMock, patch

from fact_checker.services.search import search_web


def test_search_web_returns_results():
    mock_results = {
        "results": [
            {"title": "Test Page", "url": "https://example.com", "content": "Test content"},
        ]
    }

    with patch("fact_checker.services.search.get_tavily_client") as mock_get:
        mock_client = MagicMock()
        mock_client.search.return_value = mock_results
        mock_get.return_value = mock_client

        results = search_web("test query")

    assert len(results) == 1
    assert results[0]["title"] == "Test Page"


def test_search_web_returns_empty_on_error():
    with patch("fact_checker.services.search.get_tavily_client") as mock_get:
        mock_client = MagicMock()
        mock_client.search.side_effect = Exception("API error")
        mock_get.return_value = mock_client

        results = search_web("test query")

    assert results == []
