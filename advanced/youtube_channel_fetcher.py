"""
YouTube Channel Fetcher - Standalone Logic Module
Fetches channel details, latest uploads and view metrics using yt-dlp.
No API key required.
"""

import re
from datetime import UTC, datetime
from statistics import mean, median
from urllib.parse import urlparse

from yt_dlp import YoutubeDL


class YouTubeChannelFetcher:
    """Fetches channel info, latest videos and metrics. No API key required."""

    MAX_VIDEOS = 500
    CONTENT_TYPES = ("videos", "shorts", "streams")

    _LIST_OPTS = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": True,
        # Derive upload dates from "3 days ago" labels
        "extractor_args": {"youtubetab": {"approximate_date": ["1"]}},
    }

    _VIDEO_OPTS = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "js_runtimes": {"deno": {}, "node": {}},
    }

    _HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com"}

    def channel_url(self, channel: str) -> str:
        """Turn a channel URL, @handle, handle or channel ID into a base channel URL."""
        channel = channel.strip()

        if "/" in channel:
            parsed = urlparse(channel if "://" in channel else f"https://{channel}")
            path = re.match(r"^/(@[^/]+|(?:channel|c|user)/[^/]+)", parsed.path)
            if parsed.hostname in self._HOSTS and path:
                return f"https://www.youtube.com/{path.group(1)}"
        elif re.fullmatch(r"UC[0-9A-Za-z_-]{22}", channel):
            return f"https://www.youtube.com/channel/{channel}"
        elif re.fullmatch(r"@?[^\s@?#&]+", channel):
            return f"https://www.youtube.com/@{channel.lstrip('@')}"

        raise ValueError(
            f"Not a channel URL, @handle or channel ID: {channel!r}. "
            "Search for channels by name to find the handle."
        )

    def fetch_channel(
        self,
        channel: str,
        max_videos: int = 30,
        content_type: str = "videos",
    ) -> dict:
        """
        Fetch channel details, its latest uploads, and metrics over those uploads.

        Args:
            channel: Channel URL, @handle or channel ID
            max_videos: Number of latest uploads to list (1-500)
            content_type: "videos", "shorts" or "streams"

        Returns:
            Dictionary with success status, channel, metrics and videos.
            View counts here are rounded by YouTube (e.g. 57000) and upload dates are
            approximate; YouTube omits views and dates for shorts. Use the metadata
            fetcher for exact values on one video.
        """
        try:
            if not 1 <= max_videos <= self.MAX_VIDEOS:
                raise ValueError(f"max_videos must be between 1 and {self.MAX_VIDEOS}")
            if content_type not in self.CONTENT_TYPES:
                raise ValueError(f"content_type must be one of {', '.join(self.CONTENT_TYPES)}")

            url = f"{self.channel_url(channel)}/{content_type}"
            with YoutubeDL({**self._LIST_OPTS, "playlistend": max_videos}) as ydl:
                info = ydl.extract_info(url, download=False)

            videos = [self._video(entry) for entry in info.get("entries") or [] if entry]
            subscribers = info.get("channel_follower_count")
            if subscribers is None and videos:
                subscribers = self._subscribers_from_videos(videos)

            return {
                "success": True,
                "channel": {
                    "channel_id": info.get("channel_id"),
                    "channel": info.get("channel"),
                    "handle": info.get("uploader_id"),
                    "url": info.get("channel_url"),
                    "description": info.get("description"),
                    "subscriber_count": subscribers,
                    "is_verified": info.get("channel_is_verified"),
                    "tags": info.get("tags") or [],
                },
                "content_type": content_type,
                "total_fetched": len(videos),
                "metrics": self._metrics(videos, subscribers),
                "videos": videos,
            }

        except ValueError as e:
            return {"success": False, "error": str(e), "error_type": "ValueError"}
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to fetch channel: {str(e)}",
                "error_type": type(e).__name__,
            }

    def _subscribers_from_videos(self, videos: list[dict]) -> int | None:
        """Channel pages no longer expose subscriber counts to yt-dlp; video pages do."""
        for video in videos[:3]:
            try:
                with YoutubeDL(self._VIDEO_OPTS) as ydl:
                    info = ydl.extract_info(video["url"], download=False)
            except Exception:
                # Optional extra: the channel listing is still useful without it
                continue
            # yt-dlp misreads the count on videos credited to several channels
            if len(info.get("creators") or []) > 1:
                continue
            if info.get("channel_follower_count") is not None:
                return info["channel_follower_count"]
        return None

    @staticmethod
    def _video(entry: dict) -> dict:
        timestamp = entry.get("timestamp")
        return {
            "video_id": entry.get("id"),
            "title": entry.get("title"),
            "url": f"https://www.youtube.com/watch?v={entry.get('id')}",
            "view_count": entry.get("view_count"),
            "duration": entry.get("duration"),
            "approx_upload_date": (
                datetime.fromtimestamp(timestamp, UTC).strftime("%Y%m%d")
                if timestamp
                else None
            ),
            "live_status": entry.get("live_status"),
        }

    @staticmethod
    def _metrics(videos: list[dict], subscribers: int | None) -> dict:
        views = [v["view_count"] for v in videos if v["view_count"] is not None]
        median_views = round(median(views)) if views else None
        return {
            "videos_sampled": len(views),
            "average_views": round(mean(views)) if views else None,
            "median_views": median_views,
            "max_views": max(views, default=None),
            "min_views": min(views, default=None),
            "median_views_per_subscriber": (
                round(median_views / subscribers, 4) if views and subscribers else None
            ),
        }
