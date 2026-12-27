# CLAUDE.md - YouTube Data Toolkit

## Project Overview

A Python REST API and library for fetching YouTube video **transcripts**, **metadata**, and **comments** without requiring a YouTube API key.

## Tech Stack

- **Python 3.12+** with **uv** for package management
- **FastAPI** + **Uvicorn** for the REST API
- **Pydantic v2** for request/response validation
- **youtube-transcript-api** for transcripts
- **yt-dlp** for video metadata
- **youtube-comment-downloader** for comments
- **ruff** for linting

## Project Structure

```
YOUTUBE/
├── advanced/                         # Core logic modules (no framework dependency)
│   ├── youtube_transcript_fetcher.py # Transcript fetching with language fallback
│   ├── youtube_metadata_fetcher.py   # Metadata via yt-dlp
│   ├── youtube_comments_fetcher.py   # Comments via youtube-comment-downloader
│   ├── youtube_search_fetcher.py     # Video/channel search via yt-dlp
│   └── youtube_channel_fetcher.py    # Channel info, uploads, metrics via yt-dlp
├── mcp/youtube_mcp.py                # MCP server (needs mcp<2)
├── basic/main.py                     # Simple CLI transcript script
├── servers/api/v1/                   # FastAPI REST API
│   ├── main.py                       # App entry point, CORS, routers
│   ├── schemas.py                    # All Pydantic request/response models
│   ├── dependencies.py               # DI providers (sys.path adds advanced/)
│   └── routes/
│       ├── transcript.py             # /api/v1/transcripts/*
│       ├── metadata.py               # /api/v1/metadata/*
│       ├── comments.py               # /api/v1/comments/*
│       ├── search.py                 # /api/v1/search/*
│       └── channels.py               # /api/v1/channels/*
├── launcher/start_api.cmd            # Windows launcher (uses .venv Python directly)
└── tests/                            # Test scripts
```

## Key Architecture Decisions

- **Core modules are framework-free**: The `advanced/` modules have no FastAPI dependency and can be used standalone or imported by any other project.
- **sys.path manipulation in dependencies.py**: The API imports core modules by adding `advanced/` to sys.path. This avoids making the project an installable package while keeping the core modules independent.
- **Every endpoint has GET + POST variants**: POST takes JSON body with full options, GET takes query params for browser/quick testing convenience.
- **No YouTube API key needed**: All three data sources use libraries that scrape directly.
- **Launcher uses absolute Python path**: `start_api.cmd` uses `.venv\Scripts\python.exe` directly (not `activate.bat`) to avoid conflicts with conda or other active environments.

## Common Commands

```bash
# Start the API server
.venv\Scripts\python -m uvicorn servers.api.v1.main:app --reload --host 127.0.0.1 --port 8000

# Or via launcher
cd launcher && start_api.cmd

# Install dependencies
uv pip install -r requirements.txt --python .venv/Scripts/python.exe

# Lint
ruff check .

# Run tests (offline; needs pytest and httpx)
.venv\Scripts\python -m pytest
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST/GET | `/api/v1/transcripts/fetch` | Fetch transcript |
| POST | `/api/v1/transcripts/available` | List available transcripts |
| POST/GET | `/api/v1/metadata/fetch` | Fetch video metadata |
| POST/GET | `/api/v1/comments/fetch` | Fetch video comments |
| POST/GET | `/api/v1/search/fetch` | Search videos or channels |
| POST/GET | `/api/v1/channels/fetch` | Channel details, uploads, metrics |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |

## Code Conventions

- All core fetcher classes follow the same pattern: `extract_video_id()` + main `fetch_*()` method returning `{"success": bool, ...}` dicts
- Error responses always include `success: false`, `error`, and `error_type` fields
- Pydantic models are all in `schemas.py` grouped by section (Transcript, Metadata, Comments, Health)
- Dependencies use `@lru_cache()` for singleton fetcher instances

## Important Notes

- The `.venv` is a uv-managed virtual environment (not conda). When running from a terminal that already has conda active, always invoke `.venv\Scripts\python.exe` directly.
- `yt-dlp` metadata extraction is slower than the other two fetchers (~2-5s) because it parses the full video page.
- `youtube-comment-downloader` fetches comments via generator — for videos with millions of comments, always set `max_comments` to avoid long waits.
- The REST API has no authentication: it binds to 127.0.0.1 and only accepts local hosts and origins. `CORS_ORIGINS` and `ALLOWED_HOSTS` open it up.
- Fetchers block. API routes are plain `def` (FastAPI runs them in threads) and MCP tools use `_run()`: keep it that way.
- Never print to stdout in `advanced/`: the MCP server uses stdout for its protocol.
- yt-dlp needs a JavaScript runtime (Node 22+ or deno) for full YouTube support.
- The `basic/main.py` script only handles transcripts (the original functionality). Everything else is in `advanced/`, the API and the MCP server.
