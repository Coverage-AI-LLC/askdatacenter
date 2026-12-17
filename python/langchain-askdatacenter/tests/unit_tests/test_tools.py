import json

import httpx
from askdatacenter import Client
from langchain_tests.unit_tests import ToolsUnitTests

from langchain_askdatacenter import (AskDatacenterGetDataset, AskDatacenterRetriever, AskDatacenterSearch,
                                     AskDatacenterToolkit)

HIT = {"dataset": "hello/us-unemployment", "title": "US unemployment", "about": "4.2% in 2026-09", "rows": 140}


def fake_client(payload):
    def handler(req):
        body = json.loads(req.content)
        fake_client.args = body["params"]
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": {
            "content": [{"type": "text", "text": json.dumps(payload)}], "isError": False}})
    return Client(http=httpx.Client(transport=httpx.MockTransport(handler)))


class TestSearchStandard(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return AskDatacenterSearch

    @property
    def tool_invoke_params_example(self):
        return {"query": "us unemployment rate", "limit": 3}


class TestGetStandard(ToolsUnitTests):
    @property
    def tool_constructor(self):
        return AskDatacenterGetDataset

    @property
    def tool_invoke_params_example(self):
        return {"dataset": "hello/us-unemployment", "start": "2024-01", "limit": 5}


def test_search_tool_returns_json():
    out = AskDatacenterSearch(client=fake_client([HIT])).invoke({"query": "jobs", "limit": 1})
    assert json.loads(out)[0]["dataset"] == HIT["dataset"]
    assert fake_client.args["arguments"] == {"q": "jobs", "limit": 1}


def test_get_tool_maps_dates():
    AskDatacenterGetDataset(client=fake_client({"rows": []})).invoke(
        {"dataset": "a/b", "start": "2024-01", "end": "2024-06"})
    assert fake_client.args["arguments"] == {"dataset": "a/b", "from": "2024-01", "to": "2024-06", "limit": 100}


def test_toolkit_and_retriever():
    assert [t.name for t in AskDatacenterToolkit().get_tools()] == ["askdatacenter_search",
                                                                    "askdatacenter_get_dataset"]
    docs = AskDatacenterRetriever(client=fake_client([HIT]), k=1).invoke("jobs")
    assert docs[0].page_content == "US unemployment\n4.2% in 2026-09"
    assert docs[0].metadata["url"] == "https://askdatacenter.com/hub/hello/us-unemployment"
