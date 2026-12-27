"""
YouTube Transcript API - FastAPI Application

A REST API for fetching YouTube video transcripts with multi-language support,
automatic translation, and time-based chunking capabilities.

Run the server:
    uvicorn main:app --reload --host 127.0.0.1 --port 8000

Or from the project root:
    uvicorn servers.api.v1.main:app --reload --host 127.0.0.1 --port 8000
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.openapi.utils import get_openapi

from . import __version__
from .routes import (
    channels_router,
    comments_router,
    metadata_router,
    search_router,
    transcript_router,
)
from .schemas import HealthResponse

# ============================================================================
# Application Configuration
# ============================================================================

app = FastAPI(
    title="YouTube Data API",
    description="""
## Overview

A powerful REST API for fetching YouTube video **transcripts**, **metadata**, and **comments**
with intelligent multi-language support. No YouTube API key required.

## Features

- **Transcripts**: Multi-language support, intelligent fallback, auto-translation, time-based chunking
- **Metadata**: Title, description, views, likes, tags, categories, channel info, and more (via yt-dlp)
- **Comments**: Fetch comments sorted by popular or recent, with reply detection (via youtube-comment-downloader)
- **Search**: Find videos or channels (via yt-dlp)
- **Channels**: Channel details, latest uploads and view metrics (via yt-dlp)

## Quick Start

```python
import requests

# Fetch a transcript
requests.post("http://localhost:8000/api/v1/transcripts/fetch",
    json={"video_url": "https://www.youtube.com/watch?v=VIDEO_ID"})

# Fetch metadata
requests.post("http://localhost:8000/api/v1/metadata/fetch",
    json={"video_url": "https://www.youtube.com/watch?v=VIDEO_ID"})

# Fetch comments
requests.post("http://localhost:8000/api/v1/comments/fetch",
    json={"video_url": "https://www.youtube.com/watch?v=VIDEO_ID", "max_comments": 50})
```
""",
    version=__version__,
    contact={
        "name": "API Support",
    },
    license_info={
        "name": "MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ============================================================================
# Access Control
# ============================================================================
# The API has no authentication, so by default it only serves this machine.
# CORS_ORIGINS and ALLOWED_HOSTS (comma-separated) open it to more sites and hosts.

def _env_list(name: str) -> list[str]:
    return [item.strip() for item in os.getenv(name, "").split(",") if item.strip()]


app.add_middleware(
    CORSMiddleware,
    allow_origins=_env_list("CORS_ORIGINS"),
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", *_env_list("ALLOWED_HOSTS")],
)

# ============================================================================
# Include Routers
# ============================================================================

app.include_router(
    transcript_router,
    prefix="/api/v1",
    responses={404: {"description": "Not found"}},
)

app.include_router(
    metadata_router,
    prefix="/api/v1",
    responses={404: {"description": "Not found"}},
)

app.include_router(
    comments_router,
    prefix="/api/v1",
    responses={404: {"description": "Not found"}},
)

app.include_router(
    search_router,
    prefix="/api/v1",
    responses={404: {"description": "Not found"}},
)

app.include_router(
    channels_router,
    prefix="/api/v1",
    responses={404: {"description": "Not found"}},
)

# ============================================================================
# Root Endpoints
# ============================================================================

@app.get(
    "/",
    tags=["Root"],
    summary="API Root",
    description="Returns basic API information and links to documentation."
)
async def root():
    """
    Root endpoint providing API information.

    Returns:
        dict: API information with documentation links
    """
    return {
        "message": "YouTube Transcript API",
        "version": __version__,
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json"
        },
        "endpoints": {
            "fetch_transcript": "/api/v1/transcripts/fetch",
            "available_transcripts": "/api/v1/transcripts/available",
            "fetch_metadata": "/api/v1/metadata/fetch",
            "fetch_comments": "/api/v1/comments/fetch",
            "search": "/api/v1/search/fetch",
            "fetch_channel": "/api/v1/channels/fetch",
            "health": "/health"
        }
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health Check",
    description="Check if the API is running and healthy."
)
async def health_check() -> HealthResponse:
    """
    Health check endpoint for monitoring.

    Returns:
        HealthResponse: API health status
    """
    return HealthResponse(
        status="healthy",
        version=__version__,
        service="youtube-data-api"
    )


# ============================================================================
# Custom OpenAPI Schema
# ============================================================================

def custom_openapi():
    """Generate custom OpenAPI schema with additional metadata."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Add custom tags metadata
    openapi_schema["tags"] = [
        {
            "name": "Transcripts",
            "description": "Operations for fetching and listing YouTube transcripts"
        },
        {
            "name": "Metadata",
            "description": "Operations for fetching YouTube video metadata"
        },
        {
            "name": "Comments",
            "description": "Operations for fetching YouTube video comments"
        },
        {
            "name": "Search",
            "description": "Search YouTube for videos or channels"
        },
        {
            "name": "Channels",
            "description": "Channel details, latest uploads and view metrics"
        },
        {
            "name": "Health",
            "description": "API health and status endpoints"
        },
        {
            "name": "Root",
            "description": "Root API information"
        }
    ]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
