"""
Channels API Routes

Endpoints for fetching YouTube channel details, latest uploads and view metrics.
"""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from ..dependencies import get_channel_fetcher
from ..schemas import ChannelErrorResponse, ChannelRequest, ChannelSuccessResponse

router = APIRouter(
    prefix="/channels",
    tags=["Channels"],
    responses={
        500: {"description": "Internal server error"},
    },
)


@router.post(
    "/fetch",
    response_model=ChannelSuccessResponse | ChannelErrorResponse,
    summary="Fetch Channel",
    description=(
        "Fetch a channel's details, latest uploads and view metrics over those uploads. "
        "Listed view counts are rounded, upload dates are approximate, and YouTube omits views "
        "for shorts. Can take up to a minute. No API key required."
    ),
)
def fetch_channel(request: ChannelRequest):
    """Fetch a channel's details, latest uploads and metrics."""
    try:
        return get_channel_fetcher().fetch_channel(
            channel=request.channel,
            max_videos=request.max_videos,
            content_type=request.content_type,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}",
        ) from e


@router.get(
    "/fetch",
    response_model=ChannelSuccessResponse | ChannelErrorResponse,
    summary="Fetch Channel (GET)",
    description="Convenience GET endpoint for fetching a channel via query parameters.",
)
def fetch_channel_get(request: Annotated[ChannelRequest, Query()]):
    """Fetch a channel via GET with query parameters."""
    return fetch_channel(request)
