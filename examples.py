"""
Examples of using the YouTube fetchers. Needs an internet connection.

Run from the project root:
    .venv/Scripts/python.exe examples.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "advanced"))

from youtube_channel_fetcher import YouTubeChannelFetcher
from youtube_comments_fetcher import YouTubeCommentsFetcher
from youtube_metadata_fetcher import YouTubeMetadataFetcher
from youtube_search_fetcher import YouTubeSearchFetcher
from youtube_transcript_fetcher import YouTubeTranscriptFetcher

VIDEO = "https://www.youtube.com/watch?v=arj7oStGLkU"


def show(title: str, result: dict, summary) -> None:
    """Print one result, or its error: fetchers report failures instead of raising."""
    print(f"\n== {title}")
    print(summary(result) if result["success"] else f"{result['error_type']}: {result['error']}")


def main() -> None:
    show(
        "Transcript in 5-minute chunks, French preferred",
        YouTubeTranscriptFetcher(preferred_languages="fr,en").fetch_transcript(VIDEO, chunk_size=300),
        lambda r: f"{r['metadata']['language']}, {len(r['chunks'])} chunks: {r['transcript'][:80]}...",
    )
    show(
        "Available transcripts",
        YouTubeTranscriptFetcher().get_available_transcripts(VIDEO),
        lambda r: ", ".join(t["language_code"] for t in r["available_transcripts"]),
    )
    show(
        "Metadata",
        YouTubeMetadataFetcher().fetch_metadata(VIDEO),
        lambda r: f"{r['metadata']['title']}: {r['metadata']['view_count']:,} views",
    )
    show(
        "Top comments",
        YouTubeCommentsFetcher().fetch_comments(VIDEO, max_comments=3, sort_by=0),
        lambda r: "\n".join(f"- {c['author']}: {c['text'][:80]}" for c in r["comments"]),
    )
    show(
        "Search",
        YouTubeSearchFetcher().search("model context protocol", max_results=3),
        lambda r: "\n".join(f"- {v['title']}" for v in r["results"]),
    )
    show(
        "Channel",
        YouTubeChannelFetcher().fetch_channel("@TED", max_videos=5),
        lambda r: f"{r['channel']['subscriber_count']} subscribers, {r['metrics']}",
    )
    show("Error handling", YouTubeTranscriptFetcher().fetch_transcript("not-a-video"), str)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
