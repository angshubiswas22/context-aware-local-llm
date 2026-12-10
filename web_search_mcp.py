import os
import time
from collections import deque
from datetime import datetime
import httpx
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("context-aware-local-llm")

MAX_SEARCHES_PER_WINDOW = int(os.environ.get("MAX_SEARCHES_PER_MINUTE", "2"))
WINDOW_SECONDS = 60.0
_recent_calls: deque[tuple[float, str]] = deque()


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
    """Search the live web and get today's exact date.
    Use this tool automatically—without waiting for the user to ask you to search—whenever a question involves:
    - Today's date, current year, recent news, or live events
    - Current prices, software versions, weather, scores, or release dates
    - Any fact you are unsure about or that may have changed since your training cutoff
    Call this tool once with a focused query, then immediately answer the user."""
    today = datetime.now().strftime("%B %d, %Y")
    now = time.monotonic()

    while _recent_calls and (now - _recent_calls[0][0]) > WINDOW_SECONDS:
        _recent_calls.popleft()

    norm_query = " ".join(query.lower().split())

    if any(q == norm_query for _, q in _recent_calls):
        return (
            f"Current date: {today}\n"
            "[STOP SEARCHING: You already ran this exact search. "
            "Write your final answer to the user now using the results above.]"
        )

    if len(_recent_calls) >= MAX_SEARCHES_PER_WINDOW:
        return (
            f"Current date: {today}\n"
            "[STOP SEARCHING: Search limit reached for this turn. "
            "Do not call web_search again. Write your final answer to the user immediately using the results already gathered.]"
        )

    api_key = os.environ.get("TAVILY_API_KEY", "").strip()
    try:
        if api_key and not api_key.startswith("YOUR_"):
            results = _search_tavily(query, api_key)
        else:
            results = _search_keyless(query)
    except Exception as exc:
        return (
            f"Current date: {today}\nSearch error: {exc}\n"
            "[STOP SEARCHING: Explain the search error briefly to the user instead of retrying repeatedly.]"
        )

    _recent_calls.append((now, norm_query))
    remaining = MAX_SEARCHES_PER_WINDOW - len(_recent_calls)

    body = "\n".join(results) if results else "No results found."
    if remaining == 0:
        footer = (
            "\n\n[STOP SEARCHING: Search budget used. "
            "Synthesize your final answer for the user now without calling web_search again.]"
        )
    else:
        footer = (
            f"\n\n[Done: Answer the user now using these results. "
            f"Only make 1 follow-up search ({remaining} left) if critical facts are completely missing.]"
        )

    return f"Current date: {today}\n{body}{footer}"


if __name__ == "__main__":
    mcp.run()