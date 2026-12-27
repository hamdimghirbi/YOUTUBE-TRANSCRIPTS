"""
Dependency injection for FastAPI.

This module provides reusable dependencies that can be injected
into route handlers using FastAPI's Depends() mechanism.
"""

import sys
from functools import lru_cache
from pathlib import Path

# Add the advanced module to the path for importing
ADVANCED_MODULE_PATH = Path(__file__).parent.parent.parent.parent / "advanced"
if str(ADVANCED_MODULE_PATH) not in sys.path:
    sys.path.insert(0, str(ADVANCED_MODULE_PATH))

from youtube_channel_fetcher import YouTubeChannelFetcher
from youtube_comments_fetcher import YouTubeCommentsFetcher
from youtube_metadata_fetcher import YouTubeMetadataFetcher
from youtube_search_fetcher import YouTubeSearchFetcher
from youtube_transcript_fetcher import YouTubeTranscriptFetcher

# ============================================================================
# Transcript Dependencies
# ============================================================================

@lru_cache
def get_default_fetcher() -> YouTubeTranscriptFetcher:
    """
    Get a cached instance of the default transcript fetcher.

    Uses LRU cache to reuse the same instance across requests,
    which is safe since the fetcher is stateless after initialization.

    Returns:
        YouTubeTranscriptFetcher: Default fetcher instance with standard language preferences
    """
    return YouTubeTranscriptFetcher(preferred_languages="en,fr,es,de,pt")


def get_fetcher(preferred_languages: str = "en,fr,es,de,pt") -> YouTubeTranscriptFetcher:
    """
    Create a new transcript fetcher with custom language preferences.

    Args:
        preferred_languages: Comma-separated language codes in order of preference

    Returns:
        YouTubeTranscriptFetcher: New fetcher instance with specified language preferences
    """
    return YouTubeTranscriptFetcher(preferred_languages=preferred_languages)


# ============================================================================
# Metadata Dependencies
# ============================================================================

@lru_cache
def get_metadata_fetcher() -> YouTubeMetadataFetcher:
    """Get a cached instance of the metadata fetcher."""
    return YouTubeMetadataFetcher()


# ============================================================================
# Comments Dependencies
# ============================================================================

@lru_cache
def get_comments_fetcher() -> YouTubeCommentsFetcher:
    """Get a cached instance of the comments fetcher."""
    return YouTubeCommentsFetcher()


# ============================================================================
# Search and Channel Dependencies
# ============================================================================

@lru_cache
def get_search_fetcher() -> YouTubeSearchFetcher:
    """Get a cached instance of the search fetcher."""
    return YouTubeSearchFetcher()


@lru_cache
def get_channel_fetcher() -> YouTubeChannelFetcher:
    """Get a cached instance of the channel fetcher."""
    return YouTubeChannelFetcher()
