import json

import httpx
import pytest

from askdatacenter import AskDatacenterError, Client


def _client(handler):
    return Client(http=httpx.Client(transport=httpx.MockTransport(handler)))


def _ok(payload):
    def handler(req):
        body = json.loads(req.content)
        assert body["method"] == "tools/call"
        handler.args = body["params"]
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": {
            "content": [{"type": "text", "text": json.dumps(payload)}], "isError": False}})
    return handler


def test_search_parses_hits():
    h = _ok([{"dataset": "a/b", "title": "T"}])
    assert _client(h).search("jobs", limit=1) == [{"dataset": "a/b", "title": "T"}]
    assert h.args == {"name": "hub_search", "arguments": {"q": "jobs", "limit": 1}}


def test_get_maps_start_end_and_drops_none():
    h = _ok({"rows": []})
    _client(h).get("a/b", start="2024-01", limit=5)
    assert h.args["arguments"] == {"dataset": "a/b", "from": "2024-01", "limit": 5}


def test_retries_429(monkeypatch):
    monkeypatch.setattr("askdatacenter.time.sleep", lambda s: None)
    calls = []

    def handler(req):
        calls.append(1)
        if len(calls) < 3:
            return httpx.Response(429, headers={"retry-after": "1"})
        return _ok([])(req)
    assert _client(handler).search("x") == []
    assert len(calls) == 3


def test_event_stream_and_tool_error():
    def handler(req):
        msg = {"jsonrpc": "2.0", "id": 1, "result": {"content": [{"type": "text", "text": "no such dataset"}],
                                                     "isError": True}}
        return httpx.Response(200, text="event: message\ndata: " + json.dumps(msg) + "\n\n",
                              headers={"content-type": "text/event-stream"})
    with pytest.raises(AskDatacenterError, match="no such dataset"):
        _client(handler).get("x/y")
