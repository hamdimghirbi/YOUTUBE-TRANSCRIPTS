"""
Transcript API Routes

This module contains all endpoints related to YouTube transcript operations.
"""

from fastapi import APIRouter, HTTPException, status
from typing import Union

from ..schemas import (
    TranscriptRequest,
    TranscriptSuccessResponse,
    TranscriptErrorResponse,
    AvailableTranscriptsRequest,
    AvailableTranscriptsSuccessResponse,
    AvailableTranscriptsErrorResponse,
)
from ..dependencies import get_fetcher

router = APIRouter(
    prefix="/transcripts",
    tags=["Transcripts"],
    responses={
        500: {"description": "Internal server error"},
    }
)


@router.post(
    "/fetch",
    response_model=Union[TranscriptSuccessResponse, TranscriptErrorResponse],
    status_code=status.HTTP_200_OK,
    summary="Fetch YouTube transcript",
    description="""
Fetch the transcript for a YouTube video with intelligent language fallback.

## Features:
- **Multi-language support**: Specify preferred languages in order of priority
- **Automatic fallback**: Falls back through manual transcripts, auto-generated, then any available
- **Auto-translation**: Can translate to English if preferred language unavailable
- **Chunking**: Optionally split transcript into time-based chunks for processing

## Language Fallback Strategy:
1. Try manual transcripts in preferred languages
2. Try auto-generated transcripts in preferred languages
3. Get any available transcript and translate to English (if enabled)

## Example Usage:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/transcripts/fetch",
    json={
        "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "preferred_languages": "en,fr,es",
        "chunk_size": 60,
        "attempt_translation": True
    }
)
print(response.json())
```
""",
    responses={
        200: {
            "description": "Transcript fetched successfully or error details",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful response",
                            "value": {
                                "success": True,
                                "transcript": "Hello and welcome to this video...",
                                "metadata": {
                                    "video_id": "dQw4w9WgXcQ",
                                    "video_url": "https://youtube.com/watch?v=dQw4w9WgXcQ",
                                    "language": "en",
                                    "is_auto_generated": False,
                                    "total_entries": 150,
                                    "duration_seconds": 213.5,
                                    "chunk_size": 60,
                                    "num_chunks": 4
                                },
                                "chunks": [
                                    "Hello and welcome to this video...",
                                    "In this section we will cover...",
                                    "Let me show you how...",
                                    "Thank you for watching..."
                                ]
                            }
                        },
                        "error": {
                            "summary": "Error response",
                            "value": {
                                "success": False,
                                "error": "Transcripts are disabled for this video",
                                "error_type": "TranscriptsDisabled",
                                "video_id": "dQw4w9WgXcQ"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def fetch_transcript(
    request: TranscriptRequest
) -> Union[TranscriptSuccessResponse, TranscriptErrorResponse]:
    """
    Fetch a YouTube video transcript.

    Args:
        request: TranscriptRequest containing video URL and options

    Returns:
        TranscriptSuccessResponse on success with transcript and metadata
        TranscriptErrorResponse on failure with error details
    """
    try:
        fetcher = get_fetcher(request.preferred_languages)
        result = fetcher.fetch_transcript(
            video_url=request.video_url,
            chunk_size=request.chunk_size,
            attempt_translation=request.attempt_translation
        )
        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post(
    "/available",
    response_model=Union[AvailableTranscriptsSuccessResponse, AvailableTranscriptsErrorResponse],
    status_code=status.HTTP_200_OK,
    summary="List available transcripts",
    description="""
List all available transcripts for a YouTube video without fetching the content.

This endpoint is useful for:
- Discovering what languages are available for a video
- Checking if a video has auto-generated or manual transcripts
- Finding available translation options

## Example Usage:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/transcripts/available",
    json={"video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
)
print(response.json())
```
""",
    responses={
        200: {
            "description": "Available transcripts listed successfully or error details",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful response",
                            "value": {
                                "success": True,
                                "video_id": "dQw4w9WgXcQ",
                                "available_transcripts": [
                                    {
                                        "language": "English",
                                        "language_code": "en",
                                        "is_generated": False,
                                        "is_translatable": True,
                                        "translation_languages": [
                                            {"code": "fr", "name": "French"},
                                            {"code": "es", "name": "Spanish"}
                                        ]
                                    },
                                    {
                                        "language": "English (auto-generated)",
                                        "language_code": "en",
                                        "is_generated": True,
                                        "is_translatable": True,
                                        "translation_languages": []
                                    }
                                ],
                                "total_available": 2
                            }
                        },
                        "error": {
                            "summary": "Error response",
                            "value": {
                                "success": False,
                                "error": "Could not extract video ID from: invalid-url",
                                "error_type": "ValueError"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def list_available_transcripts(
    request: AvailableTranscriptsRequest
) -> Union[AvailableTranscriptsSuccessResponse, AvailableTranscriptsErrorResponse]:
    """
    List available transcripts for a YouTube video.

    Args:
        request: AvailableTranscriptsRequest containing video URL

    Returns:
        AvailableTranscriptsSuccessResponse on success with transcript list
        AvailableTranscriptsErrorResponse on failure with error details
    """
    try:
        fetcher = get_fetcher()
        result = fetcher.get_available_transcripts(request.video_url)
        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get(
    "/fetch",
    response_model=Union[TranscriptSuccessResponse, TranscriptErrorResponse],
    status_code=status.HTTP_200_OK,
    summary="Fetch transcript (GET)",
    description="""
Fetch transcript using a GET request with query parameters.

This is a convenience endpoint that accepts either a full YouTube URL or a video ID.

## Example Usage:
```
GET /api/v1/transcripts/fetch?video=dQw4w9WgXcQ
GET /api/v1/transcripts/fetch?video=https://www.youtube.com/watch?v=dQw4w9WgXcQ
GET /api/v1/transcripts/fetch?video=dQw4w9WgXcQ&chunk_size=60&languages=en,fr
```
""",
    responses={
        200: {
            "description": "Transcript fetched successfully or error details",
            "content": {
                "application/json": {
                    "examples": {
                        "success": {
                            "summary": "Successful response",
                            "value": {
                                "success": True,
                                "transcript": "Hello and welcome...",
                                "metadata": {
                                    "video_id": "dQw4w9WgXcQ",
                                    "language": "en"
                                }
                            }
                        }
                    }
                }
            }
        }
    }
)
async def fetch_transcript_get(
    video: str,
    languages: str = "en,fr,es,de,pt",
    chunk_size: int = 0,
    translate: bool = True
) -> Union[TranscriptSuccessResponse, TranscriptErrorResponse]:
    """
    Fetch transcript via GET request.

    Args:
        video: YouTube video URL or video ID
        languages: Comma-separated preferred language codes
        chunk_size: Chunk duration in seconds (0 = no chunking)
        translate: Whether to attempt translation

    Returns:
        TranscriptSuccessResponse on success
        TranscriptErrorResponse on failure
    """
    try:
        fetcher = get_fetcher(languages)
        result = fetcher.fetch_transcript(
            video_url=video,
            chunk_size=chunk_size,
            attempt_translation=translate
        )
        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
