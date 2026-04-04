"""
API Routes Package

Contains all route modules for the v1 API.
"""

from .transcript import router as transcript_router
from .metadata import router as metadata_router
from .comments import router as comments_router

__all__ = ["transcript_router", "metadata_router", "comments_router"]
