"""
Pydantic schemas for request/response models.

This module defines all the data models used for API request validation
and response serialization.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ============================================================================
# Request Models
# ============================================================================

class TranscriptRequest(BaseModel):
    """Request model for fetching a transcript."""

    video_url: str = Field(
        ...,
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"]
    )
    preferred_languages: str = Field(
        default="en,fr,es,de,pt",
        description="Comma-separated language codes in order of preference",
        examples=["en,fr,es", "en", "fr,en,de"]
    )
    chunk_size: int = Field(
        default=0,
        ge=0,
        description="Duration in seconds for chunking transcripts. 0 means no chunking.",
        examples=[0, 60, 120]
    )
    attempt_translation: bool = Field(
        default=True,
        description="Whether to attempt translation to English if preferred language not available"
    )

    @field_validator('video_url')
    @classmethod
    def validate_video_url(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('video_url cannot be empty')
        return v.strip()

    @field_validator('preferred_languages')
    @classmethod
    def validate_languages(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('preferred_languages cannot be empty')
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "preferred_languages": "en,fr,es",
                    "chunk_size": 60,
                    "attempt_translation": True
                }
            ]
        }
    }


class AvailableTranscriptsRequest(BaseModel):
    """Request model for listing available transcripts."""

    video_url: str = Field(
        ...,
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    )

    @field_validator('video_url')
    @classmethod
    def validate_video_url(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('video_url cannot be empty')
        return v.strip()


# ============================================================================
# Response Models
# ============================================================================

class TranscriptMetadata(BaseModel):
    """Metadata about the fetched transcript."""

    video_id: str = Field(description="YouTube video ID")
    video_url: str = Field(description="Full YouTube video URL")
    language: str = Field(description="Language of the transcript")
    is_auto_generated: bool = Field(description="Whether the transcript is auto-generated")
    total_entries: int = Field(description="Total number of transcript entries")
    duration_seconds: float = Field(description="Total duration in seconds")
    chunk_size: int | None = Field(default=None, description="Chunk size in seconds (if chunking was applied)")
    num_chunks: int | None = Field(default=None, description="Number of chunks (if chunking was applied)")


class TranscriptSuccessResponse(BaseModel):
    """Successful transcript response."""

    success: bool = Field(default=True, description="Indicates successful operation")
    transcript: str = Field(description="Full transcript text")
    metadata: TranscriptMetadata = Field(description="Transcript metadata")
    chunks: list[str] | None = Field(default=None, description="Chunked transcript (if chunk_size > 0)")


class TranscriptErrorResponse(BaseModel):
    """Error response for transcript operations."""

    success: bool = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")
    video_id: str | None = Field(default=None, description="Video ID if it was extracted before error")


class TranslationLanguage(BaseModel):
    """Available translation language."""

    code: str = Field(description="Language code")
    name: str = Field(description="Language name")


class AvailableTranscript(BaseModel):
    """Information about an available transcript."""

    language: str = Field(description="Language name")
    language_code: str = Field(description="Language code")
    is_generated: bool = Field(description="Whether auto-generated")
    is_translatable: bool = Field(description="Whether can be translated")
    translation_languages: list[TranslationLanguage] = Field(
        default_factory=list,
        description="Available translation languages"
    )


class AvailableTranscriptsSuccessResponse(BaseModel):
    """Successful response for available transcripts listing."""

    success: bool = Field(default=True, description="Indicates successful operation")
    video_id: str = Field(description="YouTube video ID")
    available_transcripts: list[AvailableTranscript] = Field(description="List of available transcripts")
    total_available: int = Field(description="Total number of available transcripts")


class AvailableTranscriptsErrorResponse(BaseModel):
    """Error response for available transcripts listing."""

    success: bool = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")


# ============================================================================
# Metadata Models
# ============================================================================

class MetadataRequest(BaseModel):
    """Request model for fetching video metadata."""

    video_url: str = Field(
        ...,
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"]
    )

    @field_validator('video_url')
    @classmethod
    def validate_video_url(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('video_url cannot be empty')
        return v.strip()


class VideoMetadata(BaseModel):
    """Full video metadata."""

    video_id: str = Field(description="YouTube video ID")
    title: str | None = Field(default=None, description="Video title")
    description: str | None = Field(default=None, description="Video description")
    channel: str | None = Field(default=None, description="Channel name")
    channel_id: str | None = Field(default=None, description="Channel ID")
    channel_url: str | None = Field(default=None, description="Channel URL")
    upload_date: str | None = Field(default=None, description="Upload date (YYYYMMDD)")
    duration: int | None = Field(default=None, description="Duration in seconds")
    view_count: int | None = Field(default=None, description="Total view count")
    like_count: int | None = Field(default=None, description="Like count")
    comment_count: int | None = Field(default=None, description="Comment count")
    tags: list[str] = Field(default_factory=list, description="Video tags")
    categories: list[str] = Field(default_factory=list, description="Video categories")
    thumbnail: str | None = Field(default=None, description="Thumbnail URL")
    language: str | None = Field(default=None, description="Video language")
    age_limit: int | None = Field(default=None, description="Age restriction")
    live_status: str | None = Field(default=None, description="Live status")
    availability: str | None = Field(default=None, description="Availability status")
    webpage_url: str | None = Field(default=None, description="Full webpage URL")


class MetadataSuccessResponse(BaseModel):
    """Successful metadata response."""

    success: bool = Field(default=True, description="Indicates successful operation")
    metadata: VideoMetadata = Field(description="Video metadata")


class MetadataErrorResponse(BaseModel):
    """Error response for metadata operations."""

    success: bool = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")


# ============================================================================
# Comments Models
# ============================================================================

class CommentsRequest(BaseModel):
    """Request model for fetching video comments."""

    video_url: str = Field(
        ...,
        description="YouTube video URL or video ID",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    )
    max_comments: int = Field(
        default=100,
        ge=0,
        description="Maximum number of comments to fetch (0 = all, be careful with large videos)",
        examples=[50, 100, 500]
    )
    sort_by: int = Field(
        default=1,
        ge=0,
        le=1,
        description="Sort order: 0 = popular (top comments), 1 = recent (newest first)",
        examples=[0, 1]
    )

    @field_validator('video_url')
    @classmethod
    def validate_video_url(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('video_url cannot be empty')
        return v.strip()

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "max_comments": 100,
                    "sort_by": 0
                }
            ]
        }
    }


class Comment(BaseModel):
    """A single YouTube comment."""

    id: str | None = Field(default=None, description="Comment ID")
    text: str | None = Field(default=None, description="Comment text")
    author: str | None = Field(default=None, description="Author display name")
    channel: str | None = Field(default=None, description="Author channel ID")
    votes: str | None = Field(default="0", description="Vote/like count")
    time: str | None = Field(default=None, description="Relative time (e.g. '2 days ago')")
    heart: bool = Field(default=False, description="Whether the comment has a heart from the creator")
    reply: bool = Field(default=False, description="Whether this is a reply to another comment")
    time_parsed: float | None = Field(default=None, description="Parsed timestamp")


class CommentsSuccessResponse(BaseModel):
    """Successful comments response."""

    success: bool = Field(default=True, description="Indicates successful operation")
    video_id: str = Field(description="YouTube video ID")
    total_fetched: int = Field(description="Total number of comments fetched")
    sort_by: str = Field(description="Sort order used (popular or recent)")
    comments: list[Comment] = Field(description="List of comments")


class CommentsErrorResponse(BaseModel):
    """Error response for comments operations."""

    success: bool = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")


# ============================================================================
# Search Models
# ============================================================================

class SearchRequest(BaseModel):
    """Request model for searching YouTube."""

    model_config = ConfigDict(str_strip_whitespace=True)

    query: str = Field(..., min_length=1, description="Search terms", examples=["model context protocol"])
    max_results: int = Field(default=10, ge=1, le=200, description="Number of results")
    search_type: Literal["video", "channel"] = Field(default="video", description="What to search for")


class VideoSearchResult(BaseModel):
    """A video found by a search."""

    video_id: str = Field(description="YouTube video ID")
    title: str | None = Field(default=None, description="Video title")
    url: str = Field(description="Video URL")
    channel: str | None = Field(default=None, description="Channel name")
    channel_id: str | None = Field(default=None, description="Channel ID")
    channel_url: str | None = Field(default=None, description="Channel URL")
    view_count: int | None = Field(default=None, description="View count")
    duration: int | None = Field(default=None, description="Duration in seconds")
    description: str | None = Field(default=None, description="Start of the description")
    live_status: str | None = Field(default=None, description="Live status")


class ChannelSearchResult(BaseModel):
    """A channel found by a search."""

    channel_id: str = Field(description="Channel ID")
    channel: str | None = Field(default=None, description="Channel name")
    handle: str | None = Field(default=None, description="Channel handle (e.g. '@TED')")
    url: str | None = Field(default=None, description="Channel URL")
    subscriber_count: int | None = Field(default=None, description="Subscriber count")
    description: str | None = Field(default=None, description="Start of the description")


class SearchSuccessResponse(BaseModel):
    """Successful search response."""

    success: Literal[True] = Field(default=True, description="Indicates successful operation")
    query: str = Field(description="Search terms used")
    search_type: str = Field(description="'video' or 'channel'")
    total_fetched: int = Field(description="Number of results returned")
    # Tried in order: only videos have the required video_id
    results: list[
        Annotated[VideoSearchResult | ChannelSearchResult, Field(union_mode="left_to_right")]
    ] = Field(description="Videos or channels, in relevance order")


class SearchErrorResponse(BaseModel):
    """Error response for search operations."""

    success: Literal[False] = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")


# ============================================================================
# Channel Models
# ============================================================================

class ChannelRequest(BaseModel):
    """Request model for fetching a channel."""

    model_config = ConfigDict(str_strip_whitespace=True)

    channel: str = Field(
        ...,
        min_length=1,
        description="Channel URL, @handle or channel ID",
        examples=["@TED", "https://www.youtube.com/@TED"],
    )
    max_videos: int = Field(default=30, ge=1, le=500, description="Number of latest uploads to list")
    content_type: Literal["videos", "shorts", "streams"] = Field(
        default="videos", description="Which channel tab to list"
    )


class ChannelInfo(BaseModel):
    """Channel details."""

    channel_id: str | None = Field(default=None, description="Channel ID")
    channel: str | None = Field(default=None, description="Channel name")
    handle: str | None = Field(default=None, description="Channel handle (e.g. '@TED')")
    url: str | None = Field(default=None, description="Channel URL")
    description: str | None = Field(default=None, description="Channel description")
    subscriber_count: int | None = Field(default=None, description="Subscriber count")
    is_verified: bool | None = Field(default=None, description="Whether the channel is verified")
    tags: list[str] = Field(default_factory=list, description="Channel tags")


class ChannelMetrics(BaseModel):
    """View metrics over the listed uploads only, not the channel's lifetime."""

    videos_sampled: int = Field(description="Uploads with a known view count")
    average_views: int | None = Field(default=None, description="Average views")
    median_views: int | None = Field(default=None, description="Median views")
    max_views: int | None = Field(default=None, description="Highest view count")
    min_views: int | None = Field(default=None, description="Lowest view count")
    median_views_per_subscriber: float | None = Field(
        default=None, description="Median views divided by subscribers"
    )


class ChannelVideo(BaseModel):
    """One upload in a channel listing."""

    video_id: str = Field(description="YouTube video ID")
    title: str | None = Field(default=None, description="Video title")
    url: str = Field(description="Video URL")
    view_count: int | None = Field(default=None, description="Rounded view count")
    duration: int | None = Field(default=None, description="Duration in seconds")
    approx_upload_date: str | None = Field(default=None, description="Approximate date (YYYYMMDD)")
    live_status: str | None = Field(default=None, description="Live status")


class ChannelSuccessResponse(BaseModel):
    """Successful channel response."""

    success: Literal[True] = Field(default=True, description="Indicates successful operation")
    channel: ChannelInfo = Field(description="Channel details")
    content_type: str = Field(description="Channel tab listed")
    total_fetched: int = Field(description="Number of uploads listed")
    metrics: ChannelMetrics = Field(description="View metrics over the listed uploads")
    videos: list[ChannelVideo] = Field(description="Latest uploads")


class ChannelErrorResponse(BaseModel):
    """Error response for channel operations."""

    success: Literal[False] = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")


# ============================================================================
# Health Models
# ============================================================================

class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(description="API status")
    version: str = Field(description="API version")
    service: str = Field(description="Service name")
