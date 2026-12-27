"""
API Routes Package

Contains all route modules for the v1 API.
"""

from .channels import router as channels_router
from .comments import router as comments_router
from .metadata import router as metadata_router
from .search import router as search_router
from .transcript import router as transcript_router

__all__ = [
    "transcript_router",
    "metadata_router",
    "comments_router",
    "search_router",
    "channels_router",
]
