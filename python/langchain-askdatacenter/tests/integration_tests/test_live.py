import json
import os

import pytest
from langchain_tests.integration_tests import ToolsIntegrationTests

from langchain_askdatacenter import AskDatacenterRetriever, AskDatacenterSearch

LIVE = pytest.mark.skipif(os.environ.get("ADC_LIVE") != "1", reason="set ADC_LIVE=1 to hit askdatacenter.com")


@LIVE
class TestSearchLive(ToolsIntegrationTests):
    @property
    def tool_constructor(self):
        return AskDatacenterSearch

    @property
    def tool_invoke_params_example(self):
        return {"query": "us unemployment rate", "limit": 2}


@LIVE
def test_live_retriever():
    docs = AskDatacenterRetriever(k=2).invoke("us unemployment rate")
    assert docs and docs[0].metadata["dataset"]


@LIVE
def test_live_search_json():
    assert json.loads(AskDatacenterSearch().invoke({"query": "rent", "limit": 1}))
