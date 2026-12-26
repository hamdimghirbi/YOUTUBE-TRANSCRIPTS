# YouTube MCP — Claude Desktop Setup

## Prerequisites

Make sure the project `.venv` already has all dependencies installed:

```bash
cd C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE
uv pip install -r requirements.txt --python .venv\Scripts\python.exe
uv pip install -r mcp\requirements_mcp.txt --python .venv\Scripts\python.exe
```

---

## Claude Desktop Configuration

Open your Claude Desktop config file:

```
%APPDATA%\Claude\claude_desktop_config.json
```

Add the following entry inside `"mcpServers"`:

```json
{
  "mcpServers": {
    "youtube": {
      "command": "C:\\Users\\mghir\\OneDrive\\Bureau\\GitHub\\Projects\\YOUTUBE\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\Users\\mghir\\OneDrive\\Bureau\\GitHub\\Projects\\YOUTUBE\\mcp\\youtube_mcp.py"
      ],
      "env": { "MCP_TRANSPORT": "stdio" }
    }
  }
}
```

> **Note**: `MCP_TRANSPORT` is required here: the server defaults to HTTP, for Docker.
>
> Use double backslashes `\\` in JSON. Do NOT use `activate.bat` — call
> `.venv\Scripts\python.exe` directly to avoid conda conflicts (same pattern as your `start_api.cmd`).

Then **restart Claude Desktop**. You should see the YouTube tools available in the tool menu.

---

## Available Tools

| Tool | What it does |
|---|---|
| `youtube_fetch_transcript` | Full transcript with multi-lang fallback + optional chunking |
| `youtube_list_transcripts` | List available languages without downloading |
| `youtube_fetch_metadata` | Title, views, likes, tags, duration, channel info |
| `youtube_fetch_comments` | Comments sorted by popular or recent |
| `youtube_search` | Search for videos or channels |
| `youtube_fetch_channel` | Channel details, latest uploads, view metrics |
| `youtube_extract_video_id` | Parse any YouTube URL format into a video ID |

---

## Example prompts for Claude Desktop

```
Fetch the transcript of https://www.youtube.com/watch?v=arj7oStGLkU in French, chunked every 5 minutes.

Get the metadata and top 20 comments for this video: https://youtu.be/dQw4w9WgXcQ

What languages are available for this video? https://www.youtube.com/watch?v=arj7oStGLkU

Summarise the most popular comments on this video and tell me the overall sentiment.
```

---

## Docker Deployment

Run both the REST API and MCP server via Docker Compose:

```bash
cd C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE
docker compose up --build
```

This starts:
- **REST API** on `http://localhost:8000` (Swagger UI at `/docs`)
- **MCP server** on `http://localhost:8001/mcp` (streamable HTTP transport)

### Connecting Claude Desktop to the Docker MCP server

```json
{
  "mcpServers": {
    "youtube": {
      "type": "streamable-http",
      "url": "http://localhost:8001/mcp"
    }
  }
}
```

### CORS (production)

The REST API only accepts local web origins by default. Set `CORS_ORIGINS` in `docker-compose.yml` to allow more:

```yaml
environment:
  CORS_ORIGINS: "https://myapp.com,https://admin.myapp.com"
```

---

## Testing locally (without Claude Desktop)

```bash
cd C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE
.venv\Scripts\python.exe -m mcp dev mcp\youtube_mcp.py
```

This opens the **MCP Inspector** in your browser where you can call each tool manually.
