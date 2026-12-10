# context-aware-local-llm

A lightweight, keyless Model Context Protocol (MCP) server that gives **any tool-capable local LLM** real-time date awareness, live web search, and permission-prompted internet access—with no model weight modifications and no API keys required.

## Features

* **Model-Agnostic:** Works with any local LLM trained for native tool calling (`gpt-oss`, Qwen 2.5/3, Llama 3.1–3.3, Mistral, Granite, etc.).
* **Keyless by Default:** Uses `ddgs` metasearch out of the box—no accounts, signups, or rate-limited shared keys.
* **Live Date Injection:** Automatically prepends the user's current local date to search results so models stop answering from outdated training cutoffs.
* **Offline-First & Permission-Gated:** Your model stays completely offline until it requests `web_search` and you approve the tool call.
* **Optional Tavily Upgrade (BYOK):** Paste your own free Tavily API key into `mcp.json` to switch to Tavily AI summaries automatically.

## Requirements

* [uv](https://docs.astral.sh/uv/) installed (`uv` manages Python dependencies automatically in an isolated cache—no manual `pip install` or virtual environment needed).
* A tool-capable local LLM loaded with a context length of **at least `8192` tokens** (recommended: `8192`–`16384`).

## Quick Start

### LM Studio
1. Load any tool-capable model in LM Studio and set **Context Length** to `8192` (or higher for multi-turn research).
2. Open **Integrations (Hammer icon) → Install → Edit `mcp.json`** and paste the contents of [`mcp.json`](./mcp.json).
3. Ask a current-events or date-sensitive question and click **Allow** when LM Studio prompts for `web_search`.

### Ollama (via `ollmcp`)

1. **Set the context window to at least `8192` tokens** (recommended `8192`–`16384` so search results fit cleanly alongside chat history):
   * **Ollama Desktop app:** Open **Settings**, set **Context Length** to `8192` (or `16384`), and restart Ollama if prompted.
   * **Ollama CLI / background server:** Set `OLLAMA_CONTEXT_LENGTH=8192` before starting Ollama so every model uses an 8k context automatically:
     ```bash
     # macOS / Linux
     OLLAMA_CONTEXT_LENGTH=8192 ollama serve
     ```
     ```powershell
     # Windows (PowerShell)
     $env:OLLAMA_CONTEXT_LENGTH="8192"; ollama serve
     ```
2. **Connect the MCP server:** Ollama does not include a built-in MCP client, so connect any tool-capable Ollama model using [`ollmcp`](https://github.com/jonigl/mcp-client-for-ollama):
   ```bash
   git clone [https://github.com/YOUR_GITHUB_USERNAME/context-aware-local-llm.git](https://github.com/YOUR_GITHUB_USERNAME/context-aware-local-llm.git)
   cd context-aware-local-llm
   uvx ollmcp --servers-json mcp.json
   ```

### Other MCP Hosts (Cline, Continue, Claude Desktop, Open WebUI)
* **Local `stdio` hosts:** Copy the `context-aware-search` block from [`mcp.json`](./mcp.json) into your client's MCP configuration file.
* **Open WebUI:** Expose the script via [`mcpo`](https://github.com/open-webui/mcpo) using the same `uv run` command from `mcp.json`.

## Optional: Bring Your Own Tavily Key

By default, `"TAVILY_API_KEY": ""` uses keyless `ddgs` search. If you prefer Tavily's AI-summarized results, get a free key at [app.tavily.com](https://app.tavily.com) and add it to your local `mcp.json`:

```json
"env": {
  "TAVILY_API_KEY": "tvly-your-personal-key-here"
}
```

## License

Apache 2.0