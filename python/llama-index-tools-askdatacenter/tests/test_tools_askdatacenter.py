import json
import os

import httpx
import pytest
from askdatacenter import Client
from llama_index.core.tools.tool_spec.base import BaseToolSpec

from llama_index.tools.askdatacenter import AskDatacenterToolSpec


def fake_client(payload):
    def handler(req):
        body = json.loads(req.content)
        fake_client.args = body["params"]
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": {
            "content": [{"type": "text", "text": json.dumps(payload)}], "isError": False}})
    return Client(http=httpx.Client(transport=httpx.MockTransport(handler)))


def test_class():
    assert BaseToolSpec.__name__ in [b.__name__ for b in AskDatacenterToolSpec.__mro__]


def test_tool_list_and_calls():
    spec = AskDatacenterToolSpec(client=fake_client([{"dataset": "a/b"}]))
    tools = {t.metadata.name: t for t in spec.to_tool_list()}
    assert set(tools) == {"search_datasets", "get_dataset"}
    assert tools["search_datasets"](query="jobs", limit=1).raw_output == [{"dataset": "a/b"}]
    assert fake_client.args["arguments"] == {"q": "jobs", "limit": 1}
    tools["get_dataset"](dataset="a/b", start="2024-01")
    assert fake_client.args["arguments"] == {"dataset": "a/b", "from": "2024-01", "limit": 100}


@pytest.mark.skipif(os.environ.get("ADC_LIVE") != "1", reason="set ADC_LIVE=1 to hit askdatacenter.com")
def test_live():
    spec = AskDatacenterToolSpec()
    hit = spec.search_datasets("us unemployment rate", limit=1)[0]
    assert spec.get_dataset(hit["dataset"], limit=2)["returned"] <= 2
