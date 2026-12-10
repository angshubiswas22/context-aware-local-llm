import os
from datetime import datetime
import httpx
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("context-aware-local-llm")


def _search_tavily(query: str, api_key: str) -> list[str]:
    resp = httpx.post(
        "https://api.tavily.com/search",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"query": query, "max_results": 5, "include_answer": True},
        timeout=20.0,
    )
    resp.raise_for_status()
    data = resp.json()
    lines = []
    if data.get("answer"):
        lines.append(f"Summary: {data['answer']}\n")
    for item in data.get("results", []):
        lines.append(
            f"- {item.get('title', '')}: {item.get('content', '')} ({item.get('url', '')})"
        )
    return lines


def _search_keyless(query: str) -> list[str]:
    results = DDGS().text(query, max_results=5)
    return [
        f"- {r.get('title', '')}: {r.get('body', '')} ({r.get('href', '')})"
        for r in results
    ]


@mcp.tool()
def web_search(query: str) -> str:
    """Search the live web for current news, dates, prices, or recent facts beyond your training cutoff. Always use this tool for time-sensitive questions."""
    today = datetime.now().strftime("%B %d, %Y")
    api_key = os.environ.get("TAVILY_API_KEY", "").strip()

    try:
        if api_key and not api_key.startswith("YOUR_"):
            results = _search_tavily(query, api_key)
        else:
            results = _search_keyless(query)
    except Exception as exc:
        return f"Current date: {today}\nSearch error: {exc}"

    header = f"Current date: {today}\n"
    return header + ("\n".join(results) if results else "No results found.")


if __name__ == "__main__":
    mcp.run()