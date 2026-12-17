import os

import pytest

from askdatacenter import Client

pytestmark = pytest.mark.skipif(os.environ.get("ADC_LIVE") != "1", reason="set ADC_LIVE=1 to hit askdatacenter.com")


def test_live_search_and_get():
    adc = Client()
    hits = adc.search("us unemployment rate", limit=3)
    assert hits and "/" in hits[0]["dataset"]
    data = adc.get(hits[0]["dataset"], limit=2)
    assert data["returned"] <= 2 and data["cite"]["permalink"].startswith("https://askdatacenter.com/")
