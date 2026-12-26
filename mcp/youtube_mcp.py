"""
YouTube MCP Server

A Model Context Protocol server exposing YouTube data fetching tools
to Claude Desktop and other MCP clients.

Tools:
    - youtube_fetch_transcript    : Fetch transcript with chunking + multilang fallback
    - youtube_list_transcripts    : List available languages for a video
    - youtube_fetch_metadata      : Fetch video metadata (title, views, likes, tags...)
    - youtube_fetch_comments      : Fetch comments (sorted by popular or recent)
    - youtube_search              : Search for videos or channels
    - youtube_fetch_channel       : Channel details, latest uploads and view metrics
    - youtube_extract_video_id    : Extract video ID from any YouTube URL format

Usage (Claude Desktop):
    See README_MCP.md for configuration instructions.

Run locally for testing:
    python youtube_mcp.py
"""

import os
import sys
import json
from pathlib import Path
from functools import lru_cache
from typing import Literal, Optional

import anyio
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, Field, field_validator, ConfigDict

# ---------------------------------------------------------------------------
# Path setup — import advanced/ modules without making this an installable pkg
# ---------------------------------------------------------------------------
ADVANCED_PATH = Path(__file__).parent.parent / "advanced"
if str(ADVANCED_PATH) not in sys.path:
    sys.path.insert(0, str(ADVANCED_PATH))

from youtube_transcript_fetcher import YouTubeTranscriptFetcher
from youtube_metadata_fetcher import YouTubeMetadataFetcher
from youtube_comments_fetcher import YouTubeCommentsFetcher
from youtube_search_fetcher import YouTubeSearchFetcher
from youtube_channel_fetcher import YouTubeChannelFetcher

# ---------------------------------------------------------------------------
# MCP server instance
# ---------------------------------------------------------------------------
_mcp_transport = os.getenv("MCP_TRANSPORT", "streamable-http")
_mcp_host = os.getenv("MCP_HOST", "127.0.0.1")
_mcp_port = int(os.getenv("MCP_PORT", "8001"))

# The server has no authentication, so only accept requests addressed to this machine.
# Set explicitly because the SDK skips this check when binding to 0.0.0.0 (Docker).
_local_hosts = ["localhost:*", "127.0.0.1:*", "[::1]:*"]

mcp = FastMCP(
    "youtube_mcp",
    host=_mcp_host,
    port=_mcp_port,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=_local_hosts,
        allowed_origins=[f"http://{h}" for h in _local_hosts],
    ),
)

# ---------------------------------------------------------------------------
# Cached fetcher singletons (stateless after init → safe to reuse)
# ---------------------------------------------------------------------------

@lru_cache()
def _transcript_fetcher(preferred_languages: str = "en,fr,es,de,pt") -> YouTubeTranscriptFetcher:
    return YouTubeTranscriptFetcher(preferred_languages=preferred_languages)

@lru_cache()
def _metadata_fetcher() -> YouTubeMetadataFetcher:
    return YouTubeMetadataFetcher()

@lru_cache()
def _comments_fetcher() -> YouTubeCommentsFetcher:
    return YouTubeCommentsFetcher()

@lru_cache()
def _search_fetcher() -> YouTubeSearchFetcher:
    return YouTubeSearchFetcher()

@lru_cache()
def _channel_fetcher() -> YouTubeChannelFetcher:
    return YouTubeChannelFetcher()

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

async def _run(func, **kwargs) -> dict:
    """Run a blocking fetcher in a worker thread so the server stays responsive."""
    return await anyio.to_thread.run_sync(lambda: func(**kwargs))


def _to_json(data: dict) -> str:
    """Serialise a result dict to a pretty-printed JSON string."""
    return json.dumps(data, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------------------
# Input models
# ---------------------------------------------------------------------------

class TranscriptInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    video_url: str = Field(
        ...,
        description="YouTube video URL or raw video ID (e.g. 'dQw4w9WgXcQ' or 'https://youtu.be/dQw4w9WgXcQ')",
        min_length=1,
    )
    preferred_languages: str = Field(
        default="en,fr,es,de,pt",
        description="Comma-separated language codes in priority order (e.g. 'fr,en,de')",
    )
    chunk_size: int = Field(
        default=0,
        ge=0,
        description="Split transcript into chunks of this many seconds. 0 = no chunking. Useful for RAG pipelines.",
    )
    attempt_translation: bool = Field(
        default=True,
        description="If preferred language unavailable, attempt to translate to English.",
    )

    @field_validator("video_url")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("video_url cannot be empty")
        return v


class ListTranscriptsInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    video_url: str = Field(
        ...,
        description="YouTube video URL or raw video ID",
        min_length=1,
    )


class MetadataInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    video_url: str = Field(
        ...,
        description="YouTube video URL or raw video ID",
        min_length=1,
    )


class CommentsInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    video_url: str = Field(
        ...,
        description="YouTube video URL or raw video ID",
        min_length=1,
    )
    max_comments: int = Field(
        default=50,
        ge=0,
        description="Maximum number of comments to fetch. 0 = all (careful on viral videos!).",
    )
    sort_by: int = Field(
        default=0,
        ge=0,
        le=1,
        description="Sort order: 0 = popular (top comments), 1 = recent (newest first)",
    )


class SearchInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    query: str = Field(..., description="Search terms", min_length=1)
    max_results: int = Field(default=10, ge=1, le=200, description="Number of results to return")
    search_type: Literal["video", "channel"] = Field(
        default="video",
        description="Search for videos or for channels",
    )


class ChannelInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    channel: str = Field(
        ...,
        description="Channel URL, @handle or channel ID (UC...). Use youtube_search with search_type='channel' if you only know the name.",
        min_length=1,
    )
    max_videos: int = Field(
        default=30,
        ge=1,
        le=500,
        description="Number of latest uploads to list and compute metrics over",
    )
    content_type: Literal["videos", "shorts", "streams"] = Field(
        default="videos",
        description="Which channel tab to list. YouTube omits view counts for shorts.",
    )


class ExtractIdInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    url: str = Field(
        ...,
        description="Any YouTube URL format: standard, short (youtu.be), embed, or bare video ID",
        min_length=1,
    )

# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@mcp.tool(
    name="youtube_fetch_transcript",
    annotations={
        "title": "Fetch YouTube Transcript",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def youtube_fetch_transcript(params: TranscriptInput) -> str:
    """Fetch the transcript of a YouTube video with intelligent multi-language fallback.

    Tries manual transcripts first, then auto-generated ones, then translates to English
    if no preferred language is found. Supports optional time-based chunking for RAG use cases.

    Args:
        params (TranscriptInput): Input parameters containing:
            - video_url (str): YouTube URL or video ID
            - preferred_languages (str): Comma-separated language priority list
            - chunk_size (int): Chunk duration in seconds (0 = full transcript only)
            - attempt_translation (bool): Translate to English as last resort

    Returns:
        str: JSON with keys:
            - success (bool)
            - transcript (str): Full transcript text
            - chunks (List[str]): Time-based chunks if chunk_size > 0
            - metadata (dict): video_id, language, duration_seconds, num_chunks, etc.
            - error (str): Error message if success is False
            - error_type (str): Exception class name if success is False
    """
    fetcher = _transcript_fetcher(params.preferred_languages)
    result = await _run(
        fetcher.fetch_transcript,
        video_url=params.video_url,
        chunk_size=params.chunk_size,
        attempt_translation=params.attempt_translation,
    )
    return _to_json(result)


@mcp.tool(
    name="youtube_list_transcripts",
    annotations={
        "title": "List Available Transcripts",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def youtube_list_transcripts(params: ListTranscriptsInput) -> str:
    """List all available transcript languages for a YouTube video without downloading content.

    Useful for discovering what languages exist before calling youtube_fetch_transcript
    with the right preferred_languages setting.

    Args:
        params (ListTranscriptsInput): Input parameters containing:
            - video_url (str): YouTube URL or video ID

    Returns:
        str: JSON with keys:
            - success (bool)
            - video_id (str)
            - total_available (int)
            - available_transcripts (List[dict]): Each item has:
                - language (str): Human-readable name
                - language_code (str): BCP-47 code (e.g. 'fr', 'en')
                - is_generated (bool): True if auto-generated
                - is_translatable (bool)
                - translation_languages (List[dict]): Available target languages
    """
    fetcher = _transcript_fetcher()
    result = await _run(fetcher.get_available_transcripts, video_url=params.video_url)
    return _to_json(result)


@mcp.tool(
    name="youtube_fetch_metadata",
    annotations={
        "title": "Fetch YouTube Video Metadata",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
async def youtube_fetch_metadata(params: MetadataInput) -> str:
    """Fetch comprehensive metadata for a YouTube video. No API key required.

    Uses yt-dlp under the hood. Slightly slower (~2-5s) than transcript/comments
    because it parses the full video page.

    Args:
        params (MetadataInput): Input parameters containing:
            - video_url (str): YouTube URL or video ID

    Returns:
        str: JSON with keys:
            - success (bool)
            - metadata (dict): Contains:
                - video_id, title, description, channel, channel_id, channel_url
                - upload_date (YYYYMMDD), duration (seconds)
                - view_count, like_count, comment_count
                - tags (List[str]), categories (List[str])
                - thumbnail (URL), language, age_limit
                - live_status, availability, webpage_url
            - error (str): Error message if success is False
    """
    fetcher = _metadata_fetcher()
    result = await _run(fetcher.fetch_metadata, video_url=params.video_url)
    return _to_json(result)


@mcp.tool(
    name="youtube_fetch_comments",
    annotations={
        "title": "Fetch YouTube Video Comments",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
async def youtube_fetch_comments(params: CommentsInput) -> str:
    """Fetch comments from a YouTube video. No API key required.

    Comments are fetched via youtube-comment-downloader. For videos with millions
    of comments, always set max_comments to avoid very long waits.

    Args:
        params (CommentsInput): Input parameters containing:
            - video_url (str): YouTube URL or video ID
            - max_comments (int): Max number of comments (0 = all — use carefully)
            - sort_by (int): 0 = popular (top comments), 1 = recent (newest first)

    Returns:
        str: JSON with keys:
            - success (bool)
            - video_id (str)
            - total_fetched (int)
            - sort_by (str): 'popular' or 'recent'
            - comments (List[dict]): Each item has:
                - id, text, author, channel
                - votes (str, e.g. '15K'), time (str, e.g. '2 years ago')
                - heart (bool), reply (bool), time_parsed (float UNIX timestamp)
    """
    fetcher = _comments_fetcher()
    result = await _run(
        fetcher.fetch_comments,
        video_url=params.video_url,
        max_comments=params.max_comments,
        sort_by=params.sort_by,
    )
    return _to_json(result)


@mcp.tool(
    name="youtube_search",
    annotations={
        "title": "Search YouTube",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
async def youtube_search(params: SearchInput) -> str:
    """Search YouTube for videos or channels, in relevance order. No API key required.

    Args:
        params (SearchInput): Input parameters containing:
            - query (str): Search terms
            - max_results (int): 1-200
            - search_type (str): 'video' or 'channel'

    Returns:
        str: JSON with keys:
            - success (bool)
            - total_fetched (int)
            - results (List[dict]):
                - videos: video_id, title, url, channel, channel_id, view_count, duration, ...
                - channels: channel_id, channel, handle, url, subscriber_count, description
            - error (str): Error message if success is False
    """
    result = await _run(
        _search_fetcher().search,
        query=params.query,
        max_results=params.max_results,
        search_type=params.search_type,
    )
    return _to_json(result)


@mcp.tool(
    name="youtube_fetch_channel",
    annotations={
        "title": "Fetch YouTube Channel",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
async def youtube_fetch_channel(params: ChannelInput) -> str:
    """Fetch a channel's details, latest uploads and view metrics. No API key required.

    View counts in the listing are rounded by YouTube and upload dates are approximate.
    Use youtube_fetch_metadata for exact values on a single video.

    Args:
        params (ChannelInput): Input parameters containing:
            - channel (str): Channel URL, @handle or channel ID
            - max_videos (int): 1-500 latest uploads
            - content_type (str): 'videos', 'shorts' or 'streams'

    Returns:
        str: JSON with keys:
            - success (bool)
            - channel (dict): channel_id, channel, handle, description, subscriber_count, ...
            - metrics (dict): average, median, max and min views over the listed uploads only,
              plus median_views_per_subscriber
            - videos (List[dict]): video_id, title, url, view_count, duration, approx_upload_date
            - error (str): Error message if success is False
    """
    result = await _run(
        _channel_fetcher().fetch_channel,
        channel=params.channel,
        max_videos=params.max_videos,
        content_type=params.content_type,
    )
    return _to_json(result)


@mcp.tool(
    name="youtube_extract_video_id",
    annotations={
        "title": "Extract YouTube Video ID",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
async def youtube_extract_video_id(params: ExtractIdInput) -> str:
    """Extract the 11-character YouTube video ID from any URL format.

    Supports: standard watch URLs, youtu.be short URLs, embed URLs, or bare IDs.

    Args:
        params (ExtractIdInput): Input parameters containing:
            - url (str): Any YouTube URL or bare video ID

    Returns:
        str: JSON with keys:
            - success (bool)
            - video_id (str): The 11-character video ID if success is True
            - input_url (str): The original input
            - error (str): Error message if success is False
    """
    fetcher = _transcript_fetcher()
    try:
        video_id = fetcher.extract_video_id(params.url)
        return _to_json({"success": True, "video_id": video_id, "input_url": params.url})
    except ValueError as e:
        return _to_json({"success": False, "error": str(e), "input_url": params.url})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run(transport=_mcp_transport)
