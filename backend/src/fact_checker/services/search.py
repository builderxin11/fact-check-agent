from tavily import TavilyClient

from fact_checker.config import settings


def get_tavily_client() -> TavilyClient:
    return TavilyClient(api_key=settings.tavily_api_key)


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web for evidence related to a claim.

    Returns a list of dicts with keys: title, url, content.
    """
    client = get_tavily_client()
    try:
        response = client.search(query=query, max_results=max_results)
        return response.get("results", [])
    except Exception as e:
        print(f"Tavily search error: {e}")
        return []
