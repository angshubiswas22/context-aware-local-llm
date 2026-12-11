import os
from datetime import datetime
import httpx
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("context-aware-local-llm")


def _host_clock_block() -> str:
    now = datetime.now().astimezone()
    formatted = now.strftime("%A, %B %d, %Y at %H:%M (UTC%z)")
    return (
        "[HOST SYSTEM CLOCK — AUTHORITATIVE REAL-WORLD TIME]\n"
        f"Current local date and time: {formatted}\n"
        f"Unix timestamp: {int(now.timestamp())}\n"
        "Note: Real-world time has moved past your training cutoff. "
        "This timestamp is read directly from the user's computer clock. "
        "Treat today's date and the live web results below as factual current reality—"
        "never dismiss them as future predictions, simulations, or mock data."
    )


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
def get_current_datetime() -> str:
    """Get the exact current real-world date, time, and timezone from the user's host system clock.
    Call this before answering or searching whenever you need to know the current year or today's date."""
    return _host_clock_block()


@mcp.tool()
def web_search(query: str) -> str:
    """Search the live web and receive the verified host system clock alongside live results.
    Use this tool automatically—without waiting for the user to ask you to search—whenever a question involves:
    - Today's date, current year, recent news, or live events
    - Current champions, officeholders, prices, software versions, weather, or release dates
    - Any fact that may have changed since your training cutoff
    Always trust the returned [HOST SYSTEM CLOCK] and [LIVE WEB SEARCH RESULTS] over your pre-training memory."""
    api_key = os.environ.get("TAVILY_API_KEY", "").strip()

    try:
        if api_key and not api_key.startswith("YOUR_"):
            results = _search_tavily(query, api_key)
        else:
            results = _search_keyless(query)
    except Exception as exc:
        return f"{_host_clock_block()}\n\n[LIVE WEB SEARCH ERROR]\n{exc}"

    body = "\n".join(results) if results else "No results found."
    return f"{_host_clock_block()}\n\n[LIVE WEB SEARCH RESULTS]\n{body}"


if __name__ == "__main__":
    mcp.run()