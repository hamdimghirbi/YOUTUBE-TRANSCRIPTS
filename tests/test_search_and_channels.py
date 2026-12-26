"""Offline tests for the search and channel fetchers (yt-dlp is faked)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "advanced"))

import youtube_channel_fetcher as channel_mod
import youtube_search_fetcher as search_mod
from youtube_channel_fetcher import YouTubeChannelFetcher
from youtube_search_fetcher import YouTubeSearchFetcher

CHANNEL_ID = "UCAuUUnT6oDeKwE6v1NGQxug"


def fake_ydl(responses, calls):
    """Build a YoutubeDL stand-in that answers from a {url: result} dict."""

    class FakeYDL:
        def __init__(self, opts):
            self.opts = opts

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def extract_info(self, url, download):
            assert download is False
            calls.append((url, self.opts))
            result = responses[url]
            if isinstance(result, Exception):
                raise result
            return result

    return FakeYDL


def video(video_id, views):
    return {"id": video_id, "title": video_id, "view_count": views, "duration": 60.0}


@pytest.fixture
def calls():
    return []


def test_search_videos(monkeypatch, calls):
    promo = {"id": None, "title": "YouTube Primetime movies"}
    entries = [promo, video("a", 10), None, video("b", None), video("extra", 1)]
    responses = {"ytsearch7:mcp: intro": {"entries": entries}}
    monkeypatch.setattr(search_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeSearchFetcher().search("mcp: intro", max_results=2)
    assert result["success"] is True
    assert [r["video_id"] for r in result["results"]] == ["a", "b"]
    assert result["results"][0]["url"] == "https://www.youtube.com/watch?v=a"
    assert result["total_fetched"] == 2


def test_search_channels_escapes_query(monkeypatch, calls):
    url = "https://www.youtube.com/results?search_query=c%2B%2B+%26+rust&sp=EgIQAg%3D%3D"
    entry = {"id": CHANNEL_ID, "title": "TED", "uploader_id": "@TED", "channel_follower_count": 5}
    promo = {"id": None, "title": "YouTube Primetime movies"}
    responses = {url: {"entries": [promo, entry, {**entry, "title": "extra"}]}}
    monkeypatch.setattr(search_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeSearchFetcher().search("c++ & rust", max_results=1, search_type="channel")
    assert [r["channel"] for r in result["results"]] == ["TED"]
    assert result["results"][0]["channel_id"] == CHANNEL_ID
    assert result["results"][0]["subscriber_count"] == 5
    assert calls[0][1]["playlistend"] > 1


@pytest.mark.parametrize(
    "kwargs",
    [{"query": "  "}, {"query": "x", "max_results": 0}, {"query": "x", "search_type": "nope"}],
)
def test_search_rejects_bad_input(kwargs):
    result = YouTubeSearchFetcher().search(**kwargs)
    assert result["success"] is False
    assert result["error_type"] == "ValueError"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("@TED", "https://www.youtube.com/@TED"),
        ("TED", "https://www.youtube.com/@TED"),
        (CHANNEL_ID, f"https://www.youtube.com/channel/{CHANNEL_ID}"),
        ("https://www.youtube.com/@TED/videos?view=0", "https://www.youtube.com/@TED"),
        ("youtube.com/c/TEDtalks/about", "https://www.youtube.com/c/TEDtalks"),
        ("https://m.youtube.com/user/TEDtalksDirector", "https://www.youtube.com/user/TEDtalksDirector"),
    ],
)
def test_channel_url(value, expected):
    assert YouTubeChannelFetcher().channel_url(value) == expected


@pytest.mark.parametrize(
    "value",
    ["", "two words", "https://evil.example/@TED", "https://youtube.com.evil.example/@TED",
     "https://www.youtube.com/watch?v=arj7oStGLkU"],
)
def test_channel_url_rejects(value):
    with pytest.raises(ValueError):
        YouTubeChannelFetcher().channel_url(value)


def test_channel_metrics(monkeypatch, calls):
    responses = {
        "https://www.youtube.com/@TED/videos": {
            "channel": "TED",
            "channel_id": CHANNEL_ID,
            "channel_follower_count": None,
            "entries": [video("a", 100), video("b", 300), video("c", None)],
        },
        "https://www.youtube.com/watch?v=a": {"channel_follower_count": 1000},
    }
    monkeypatch.setattr(channel_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeChannelFetcher().fetch_channel("@TED", max_videos=3)
    assert result["success"] is True
    assert result["channel"]["subscriber_count"] == 1000
    assert result["metrics"] == {
        "videos_sampled": 2,
        "average_views": 200,
        "median_views": 200,
        "max_views": 300,
        "min_views": 100,
        "median_views_per_subscriber": 0.2,
    }
    assert len(result["videos"]) == 3


def test_subscribers_skip_collaboration_videos(monkeypatch, calls):
    """yt-dlp misreads the count on collaborations (281 instead of 28.1M for TED)."""
    responses = {
        "https://www.youtube.com/@TED/streams": {
            "channel": "TED",
            "entries": [video("collab", 1), video("solo", 1)],
        },
        "https://www.youtube.com/watch?v=collab": {
            "creators": ["TED", "TEDx Talks"],
            "channel_follower_count": 281,
        },
        "https://www.youtube.com/watch?v=solo": {"channel_follower_count": 28100000},
    }
    monkeypatch.setattr(channel_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeChannelFetcher().fetch_channel("@TED", content_type="streams")
    assert result["channel"]["subscriber_count"] == 28100000


def test_channel_survives_missing_subscribers(monkeypatch, calls):
    responses = {
        "https://www.youtube.com/@TED/videos": {"channel": "TED", "entries": [video("a", 100)]},
        "https://www.youtube.com/watch?v=a": RuntimeError("blocked"),
    }
    monkeypatch.setattr(channel_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeChannelFetcher().fetch_channel("@TED")
    assert result["success"] is True
    assert result["channel"]["subscriber_count"] is None
    assert result["metrics"]["median_views_per_subscriber"] is None


def test_channel_with_no_videos(monkeypatch, calls):
    responses = {"https://www.youtube.com/@TED/shorts": {"channel": "TED", "entries": []}}
    monkeypatch.setattr(channel_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeChannelFetcher().fetch_channel("@TED", content_type="shorts")
    assert result["success"] is True
    assert result["metrics"]["videos_sampled"] == 0
    assert result["metrics"]["average_views"] is None


def test_channel_error_shape(monkeypatch, calls):
    responses = {"https://www.youtube.com/@nope/videos": RuntimeError("404")}
    monkeypatch.setattr(channel_mod, "YoutubeDL", fake_ydl(responses, calls))
    result = YouTubeChannelFetcher().fetch_channel("@nope")
    assert result["success"] is False
    assert result["error_type"] == "RuntimeError"
