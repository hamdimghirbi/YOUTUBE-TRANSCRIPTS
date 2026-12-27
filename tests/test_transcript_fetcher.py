"""Offline tests for the transcript fetcher (YouTube is never contacted)."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from youtube_transcript_api._errors import NoTranscriptFound, TranscriptsDisabled

sys.path.insert(0, str(Path(__file__).parent.parent / "advanced"))

import youtube_transcript_fetcher as transcript_mod
from youtube_transcript_fetcher import YouTubeTranscriptFetcher

VIDEO_ID = "dQw4w9WgXcQ"
ENTRIES = [
    SimpleNamespace(text="hello", start=0.0, duration=30.0),
    SimpleNamespace(text="world", start=30.0, duration=30.0),
    SimpleNamespace(text="again", start=65.0, duration=5.0),
]


@pytest.fixture
def fetcher(monkeypatch):
    fetcher = YouTubeTranscriptFetcher()
    monkeypatch.setattr(fetcher, "_get_transcript_data", lambda *args: (ENTRIES, "en", False))
    return fetcher


@pytest.mark.parametrize(
    "url",
    [
        f"https://www.youtube.com/watch?v={VIDEO_ID}",
        f"https://www.youtube.com/watch?v={VIDEO_ID}&t=42s",
        f"https://youtu.be/{VIDEO_ID}",
        f"https://www.youtube.com/embed/{VIDEO_ID}",
        VIDEO_ID,
    ],
)
def test_video_id_extraction(url):
    assert YouTubeTranscriptFetcher().extract_video_id(url) == VIDEO_ID


def test_full_transcript(fetcher):
    result = fetcher.fetch_transcript(VIDEO_ID, chunk_size=0)
    assert result["success"] is True
    assert result["transcript"] == "hello world again"
    assert result["metadata"]["duration_seconds"] == 70.0
    assert "chunks" not in result


def test_chunking(fetcher):
    result = fetcher.fetch_transcript(VIDEO_ID, chunk_size=60)
    assert result["chunks"] == ["hello world", "again"]
    assert result["metadata"]["num_chunks"] == 2


def test_invalid_url_is_reported():
    result = YouTubeTranscriptFetcher().fetch_transcript("https://youtube.com/watch?v=short")
    assert result["success"] is False
    assert result["error_type"] == "ValueError"


def test_disabled_transcripts_are_reported(monkeypatch, fetcher):
    def disabled(*args):
        raise TranscriptsDisabled(VIDEO_ID)

    monkeypatch.setattr(fetcher, "_get_transcript_data", disabled)
    result = fetcher.fetch_transcript(VIDEO_ID)
    assert result["success"] is False
    assert result["error_type"] == "TranscriptsDisabled"
    assert result["video_id"] == VIDEO_ID


class FakeTranscriptList(list):
    """Transcripts available for a video, none in a preferred language."""

    def find_transcript(self, codes):
        raise NoTranscriptFound(VIDEO_ID, codes, self)

    find_generated_transcript = find_transcript


def use_transcripts(monkeypatch, transcripts):
    api = SimpleNamespace(list=lambda video_id: FakeTranscriptList(transcripts))
    monkeypatch.setattr(transcript_mod, "YouTubeTranscriptApi", lambda: api)


def test_failed_translation_keeps_stdout_clean(monkeypatch, capsys):
    """The MCP server talks over stdout, so nothing else may be printed there."""

    def translate(code):
        raise RuntimeError("blocked")

    japanese = SimpleNamespace(
        language_code="ja", is_generated=False, translate=translate, fetch=lambda: ENTRIES
    )
    use_transcripts(monkeypatch, [japanese])
    result = YouTubeTranscriptFetcher().fetch_transcript(VIDEO_ID)
    assert result["metadata"]["language"] == "ja"
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "blocked" in captured.err


def test_video_without_transcripts_is_reported(monkeypatch):
    use_transcripts(monkeypatch, [])
    result = YouTubeTranscriptFetcher().fetch_transcript(VIDEO_ID)
    assert result["error_type"] == "NoTranscriptFound"
