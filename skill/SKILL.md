---
name: youtube-data-fetcher
description: >
  Search YouTube for videos or channels, get channel details and metrics, and
  fetch complete video data (transcript, metadata, comments) for one or multiple
  videos as structured JSON. Use this skill whenever
  the user wants to find YouTube videos or channels, asks about a channel, or
  provides YouTube URLs or video IDs and wants transcript, metadata, or comments. Also triggers on phrases
  like "analyse this video", "get data from YouTube", "fetch the transcript of",
  "give me the comments of", "scrape this YouTube video", or any request
  involving YouTube video content extraction. Always use this skill instead of
  trying to browse YouTube directly.
---

# YouTube Data Fetcher Skill

Searches YouTube, fetches channel data, and fetches transcript, metadata, and comments
using the project modules in `advanced/`. No YouTube API key required.
Output is always a structured JSON object.

---

## Project location

```
C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE\
├── advanced\
│   ├── youtube_transcript_fetcher.py
│   ├── youtube_metadata_fetcher.py
│   ├── youtube_comments_fetcher.py
│   ├── youtube_search_fetcher.py
│   └── youtube_channel_fetcher.py
└── .venv\Scripts\python.exe   ← always use this Python, never conda
```

---

## Step 1 — Clarify the request

Before running any code, determine:

| Question | Default if not specified |
|---|---|
| Which data? transcript / metadata / comments | **all three** |
| Language preference for transcript | `"fr,en,es,de,pt"` |
| Chunk size for transcript (seconds) | `0` (no chunking) |
| Max comments | `50` |
| Comments sort | `0` (popular) |

If the user says "get everything" or doesn't specify → fetch all three.

---

## Step 2 — Write and run a Python script

Use `bash_tool` to execute a Python script using the project `.venv`.

### Script template

```python
import sys
sys.path.insert(0, r"C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE\advanced")

from youtube_transcript_fetcher import YouTubeTranscriptFetcher
from youtube_metadata_fetcher import YouTubeMetadataFetcher
from youtube_comments_fetcher import YouTubeCommentsFetcher
import json

VIDEOS = [
    # Replace with actual URLs or IDs from the user request
    "https://www.youtube.com/watch?v=VIDEO_ID_1",
]

PREFERRED_LANGUAGES = "fr,en,es,de,pt"
CHUNK_SIZE = 0           # seconds; 0 = no chunking
MAX_COMMENTS = 50
SORT_BY = 0              # 0 = popular, 1 = recent

transcript_fetcher = YouTubeTranscriptFetcher(preferred_languages=PREFERRED_LANGUAGES)
metadata_fetcher   = YouTubeMetadataFetcher()
comments_fetcher   = YouTubeCommentsFetcher()

results = []

for url in VIDEOS:
    entry = {"input_url": url}

    # --- Transcript ---
    t = transcript_fetcher.fetch_transcript(url, chunk_size=CHUNK_SIZE, attempt_translation=True)
    entry["transcript"] = t

    # --- Metadata ---
    m = metadata_fetcher.fetch_metadata(url)
    entry["metadata"] = m

    # --- Comments ---
    c = comments_fetcher.fetch_comments(url, max_comments=MAX_COMMENTS, sort_by=SORT_BY)
    entry["comments"] = c

    results.append(entry)

print(json.dumps(results, ensure_ascii=False, indent=2))
```

**Run with:**
```bash
C:\Users\mghir\OneDrive\Bureau\GitHub\Projects\YOUTUBE\.venv\Scripts\python.exe script.py
```

> ⚠️ Always use `.venv\Scripts\python.exe` directly — never `activate.bat` or conda python.
> `yt-dlp` metadata is slower (~2-5s per video), that is normal.

---

## Step 3 — Output JSON schema

Return the raw JSON to the user. The top-level structure is always an **array**,
even for a single video.

```jsonc
[
  {
    "input_url": "https://www.youtube.com/watch?v=VIDEO_ID",

    "transcript": {
      "success": true,
      "transcript": "Full text of the transcript...",
      "chunks": ["chunk 1 text...", "chunk 2 text..."],   // only if chunk_size > 0
      "metadata": {
        "video_id": "VIDEO_ID",
        "video_url": "https://youtube.com/watch?v=VIDEO_ID",
        "language": "en",
        "is_auto_generated": false,
        "total_entries": 142,
        "duration_seconds": 834.5,
        "chunk_size": 0,          // only if chunk_size > 0
        "num_chunks": 0           // only if chunk_size > 0
      }
      // on failure:
      // "success": false, "error": "...", "error_type": "..."
    },

    "metadata": {
      "success": true,
      "metadata": {
        "video_id": "VIDEO_ID",
        "title": "Video title",
        "description": "Full description...",
        "channel": "Channel name",
        "channel_id": "UCxxxxxxxx",
        "channel_url": "https://www.youtube.com/channel/UCxxxxxxxx",
        "upload_date": "20240315",     // YYYYMMDD
        "duration": 834,               // seconds
        "view_count": 1200000,
        "like_count": 45000,
        "comment_count": 3200,
        "tags": ["tag1", "tag2"],
        "categories": ["Education"],
        "thumbnail": "https://i.ytimg.com/vi/VIDEO_ID/maxresdefault.jpg",
        "language": "en",
        "age_limit": 0,
        "live_status": "not_live",
        "availability": "public",
        "webpage_url": "https://www.youtube.com/watch?v=VIDEO_ID"
      }
    },

    "comments": {
      "success": true,
      "video_id": "VIDEO_ID",
      "total_fetched": 50,
      "sort_by": "popular",
      "comments": [
        {
          "id": "UgxKABC123",
          "text": "Comment text here",
          "author": "Username",
          "channel": "UC...",
          "votes": "1.2K",
          "time": "3 months ago",
          "heart": false,
          "reply": false,
          "time_parsed": 1710000000.0
        }
      ]
    }
  }
]
```

---

## Step 4 — Error handling

Each sub-fetch (`transcript`, `metadata`, `comments`) is independent.
If one fails, include the error in the JSON and continue with the others:

```jsonc
"transcript": {
  "success": false,
  "error": "Transcripts are disabled for this video",
  "error_type": "TranscriptsDisabled"
}
```

Never abort the whole batch because one video or one data type failed.

---

## Search and channels

For requests about finding videos or channels, or about a channel's metrics, use:

```python
from youtube_search_fetcher import YouTubeSearchFetcher
from youtube_channel_fetcher import YouTubeChannelFetcher

YouTubeSearchFetcher().search("model context protocol", max_results=10, search_type="video")  # or "channel"
YouTubeChannelFetcher().fetch_channel("@TED", max_videos=30, content_type="videos")  # or "shorts" / "streams"
```

- `search` returns `{"success", "query", "search_type", "total_fetched", "results": [...]}`.
- `fetch_channel` returns `{"success", "channel", "content_type", "total_fetched", "metrics", "videos": [...]}`.
- `metrics` covers only the uploads listed, not the channel's lifetime.
- Channel listings have rounded views and approximate dates, and no views for shorts.
  Use the metadata fetcher for exact per-video numbers.
- If the user gives a channel name rather than a handle, search with `search_type="channel"` first.

---

## Common options reference

| Scenario | What to change |
|---|---|
| French transcript only | `PREFERRED_LANGUAGES = "fr"` |
| Chunked for RAG | `CHUNK_SIZE = 300` (5 min chunks) |
| Recent comments | `SORT_BY = 1` |
| All comments (careful!) | `MAX_COMMENTS = 0` |
| Metadata only | Remove transcript and comments blocks |
| Multiple videos | Add more URLs to the `VIDEOS` list |
