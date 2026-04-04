"""
Pydantic schemas for request/response models.

This module defines all the data models used for API request validation
and response serialization.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any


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
    chunk_size: Optional[int] = Field(default=None, description="Chunk size in seconds (if chunking was applied)")
    num_chunks: Optional[int] = Field(default=None, description="Number of chunks (if chunking was applied)")


class TranscriptSuccessResponse(BaseModel):
    """Successful transcript response."""

    success: bool = Field(default=True, description="Indicates successful operation")
    transcript: str = Field(description="Full transcript text")
    metadata: TranscriptMetadata = Field(description="Transcript metadata")
    chunks: Optional[List[str]] = Field(default=None, description="Chunked transcript (if chunk_size > 0)")


class TranscriptErrorResponse(BaseModel):
    """Error response for transcript operations."""

    success: bool = Field(default=False, description="Indicates failed operation")
    error: str = Field(description="Error message")
    error_type: str = Field(description="Type of error encountered")
    video_id: Optional[str] = Field(default=None, description="Video ID if it was extracted before error")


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
    translation_languages: List[TranslationLanguage] = Field(
        default_factory=list,
        description="Available translation languages"
    )


class AvailableTranscriptsSuccessResponse(BaseModel):
    """Successful response for available transcripts listing."""

    success: bool = Field(default=True, description="Indicates successful operation")
    video_id: str = Field(description="YouTube video ID")
    available_transcripts: List[AvailableTranscript] = Field(description="List of available transcripts")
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
    title: Optional[str] = Field(default=None, description="Video title")
    description: Optional[str] = Field(default=None, description="Video description")
    channel: Optional[str] = Field(default=None, description="Channel name")
    channel_id: Optional[str] = Field(default=None, description="Channel ID")
    channel_url: Optional[str] = Field(default=None, description="Channel URL")
    upload_date: Optional[str] = Field(default=None, description="Upload date (YYYYMMDD)")
    duration: Optional[int] = Field(default=None, description="Duration in seconds")
    view_count: Optional[int] = Field(default=None, description="Total view count")
    like_count: Optional[int] = Field(default=None, description="Like count")
    comment_count: Optional[int] = Field(default=None, description="Comment count")
    tags: List[str] = Field(default_factory=list, description="Video tags")
    categories: List[str] = Field(default_factory=list, description="Video categories")
    thumbnail: Optional[str] = Field(default=None, description="Thumbnail URL")
    language: Optional[str] = Field(default=None, description="Video language")
    age_limit: Optional[int] = Field(default=None, description="Age restriction")
    live_status: Optional[str] = Field(default=None, description="Live status")
    availability: Optional[str] = Field(default=None, description="Availability status")
    webpage_url: Optional[str] = Field(default=None, description="Full webpage URL")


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

    id: Optional[str] = Field(default=None, description="Comment ID")
    text: Optional[str] = Field(default=None, description="Comment text")
    author: Optional[str] = Field(default=None, description="Author display name")
    channel: Optional[str] = Field(default=None, description="Author channel ID")
    votes: Optional[str] = Field(default="0", description="Vote/like count")
    time: Optional[str] = Field(default=None, description="Relative time (e.g. '2 days ago')")
    heart: bool = Field(default=False, description="Whether the comment has a heart from the creator")
    reply: bool = Field(default=False, description="Whether this is a reply to another comment")
    time_parsed: Optional[float] = Field(default=None, description="Parsed timestamp")


class CommentsSuccessResponse(BaseModel):
    """Successful comments response."""

    success: bool = Field(default=True, description="Indicates successful operation")
    video_id: str = Field(description="YouTube video ID")
    total_fetched: int = Field(description="Total number of comments fetched")
    sort_by: str = Field(description="Sort order used (popular or recent)")
    comments: List[Comment] = Field(description="List of comments")


class CommentsErrorResponse(BaseModel):
    """Error response for comments operations."""

    success: bool = Field(default=False, description="Indicates failed operation")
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
