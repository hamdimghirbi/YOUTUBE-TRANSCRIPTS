"""Offline tests for the REST routes (the fetchers are faked)."""

import inspect

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from servers.api.v1.main import app
from servers.api.v1.routes import (
    channels,
    comments,
    metadata,
    search,
    transcript,
)

client = TestClient(app, base_url="http://localhost:8000")

VIDEO = {"video_id": "a", "title": "A", "url": "u", "channel": "TED", "channel_id": "UC1", "view_count": 5}
CHANNEL = {"channel_id": "UC1", "channel": "TED", "handle": "@TED", "url": "u", "subscriber_count": 9}
FAILURE = {"success": False, "error": "boom", "error_type": "DownloadError"}


class FakeFetcher:
    def __init__(self, result):
        self.result = result
        self.kwargs = None

    def search(self, **kwargs):
        self.kwargs = kwargs
        if isinstance(self.result, Exception):
            raise self.result
        return self.result

    fetch_channel = search


def use(monkeypatch, module, name, result):
    fake = FakeFetcher(result)
    monkeypatch.setattr(module, name, lambda: fake)
    return fake


def call(method, path, params):
    if method == "GET":
        return client.get(path, params=params)
    return client.post(path, json=params)


@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize(("search_type", "item"), [("video", VIDEO), ("channel", CHANNEL)])
def test_search(monkeypatch, method, search_type, item):
    result = {
        "success": True, "query": "ted", "search_type": search_type, "total_fetched": 1, "results": [item],
    }
    fake = use(monkeypatch, search, "get_search_fetcher", result)
    params = {"query": " ted ", "max_results": 3, "search_type": search_type}
    response = call(method, "/api/v1/search/fetch", params)
    assert response.status_code == 200
    returned = response.json()["results"][0]
    assert {k: returned[k] for k in item} == item
    assert ("video_id" in returned) == (search_type == "video")
    assert fake.kwargs == {"query": "ted", "max_results": 3, "search_type": search_type}


@pytest.mark.parametrize("method", ["GET", "POST"])
def test_channel(monkeypatch, method):
    result = {
        "success": True,
        "channel": {**CHANNEL, "description": None, "is_verified": True, "tags": []},
        "content_type": "videos",
        "total_fetched": 1,
        "metrics": {
            "videos_sampled": 1, "average_views": 5, "median_views": 5, "max_views": 5, "min_views": 5,
            "median_views_per_subscriber": 0.5556,
        },
        "videos": [
            {"video_id": "a", "title": "A", "url": "u", "view_count": 5, "duration": 60,
             "approx_upload_date": "20261226", "live_status": None}
        ],
    }
    fake = use(monkeypatch, channels, "get_channel_fetcher", result)
    response = call(method, "/api/v1/channels/fetch", {"channel": "@TED", "max_videos": 1})
    assert response.status_code == 200
    assert response.json() == result
    assert fake.kwargs == {"channel": "@TED", "max_videos": 1, "content_type": "videos"}


@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize(
    ("path", "params"),
    [
        ("search", {"query": "  "}),
        ("search", {"query": "x", "max_results": 0}),
        ("search", {"query": "x", "search_type": "playlist"}),
        ("channels", {"channel": ""}),
        ("channels", {"channel": "@TED", "max_videos": 501}),
        ("channels", {"channel": "@TED", "content_type": "posts"}),
    ],
)
def test_bad_input_is_refused(method, path, params):
    assert call(method, f"/api/v1/{path}/fetch", params).status_code == 422


def test_fetch_failure_is_reported(monkeypatch):
    use(monkeypatch, search, "get_search_fetcher", FAILURE)
    response = client.get("/api/v1/search/fetch", params={"query": "x"})
    assert response.status_code == 200
    assert response.json() == FAILURE


def test_unexpected_error_is_a_500(monkeypatch):
    use(monkeypatch, channels, "get_channel_fetcher", RuntimeError("boom"))
    assert client.get("/api/v1/channels/fetch", params={"channel": "@TED"}).status_code == 500


def test_routes_do_not_block_the_server():
    """Fetchers block, so routes must be plain functions, which FastAPI runs in threads."""
    for module in (channels, comments, metadata, search, transcript):
        for route in module.router.routes:
            assert isinstance(route, APIRoute)
            assert not inspect.iscoroutinefunction(route.endpoint), route.path
