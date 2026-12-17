"""Python client for askdatacenter.com: search and read free public datasets."""
from __future__ import annotations

import itertools
import json
import time
from typing import Any, Optional

import httpx

__version__ = "0.1.0"
__all__ = ["Client", "AskDatacenterError", "MCP_URL", "BASE_URL"]

BASE_URL = "https://askdatacenter.com"
MCP_URL = BASE_URL + "/mcp"
_ids = itertools.count(1)


class AskDatacenterError(RuntimeError):
    """The server answered with an error."""


def _message(r: httpx.Response) -> dict:
    """One JSON-RPC message from a JSON or an event-stream body."""
    if "text/event-stream" in r.headers.get("content-type", ""):
        data = [ln[5:].strip() for ln in r.text.splitlines() if ln.startswith("data:")]
        if not data:
            raise AskDatacenterError("empty event stream")
        return json.loads(data[-1])
    return r.json()


class Client:
    """Reads the askdatacenter Hub through its public MCP endpoint (no key needed)."""

    def __init__(self, url: str = MCP_URL, timeout: float = 60.0,
                 http: Optional[httpx.Client] = None) -> None:
        self.url = url
        self.base_url = url.rsplit("/mcp", 1)[0]
        self._http = http or httpx.Client(timeout=timeout, headers={
            "accept": "application/json, text/event-stream",
            "user-agent": f"askdatacenter-python/{__version__}",
        })

    def call(self, tool: str, arguments: dict[str, Any]) -> Any:
        """Call one MCP tool; returns its parsed JSON (or text)."""
        body = {"jsonrpc": "2.0", "id": next(_ids), "method": "tools/call",
                "params": {"name": tool,
                           "arguments": {k: v for k, v in arguments.items() if v is not None}}}
        for attempt in range(4):
            r = self._http.post(self.url, json=body)
            if r.status_code != 429 or attempt == 3:
                break
            try:
                wait = float(r.headers.get("retry-after", ""))
            except ValueError:
                wait = 2.0 ** attempt
            time.sleep(min(max(wait, 0.5), 20.0))
        r.raise_for_status()
        msg = _message(r)
        if "error" in msg:
            raise AskDatacenterError(str(msg["error"].get("message", msg["error"])))
        res = msg.get("result", {})
        text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        if res.get("isError"):
            raise AskDatacenterError(text)
        try:
            return json.loads(text)
        except ValueError:
            return text

    def search(self, q: str = "", limit: int = 10, fields: Optional[str] = None) -> list[dict]:
        """Datasets matching plain words, best match first."""
        return self.call("hub_search", {"q": q, "limit": limit, "fields": fields})

    def get(self, dataset: str, where: Optional[dict[str, str]] = None,
            start: Optional[str] = None, end: Optional[str] = None, limit: int = 500,
            latest: Optional[bool] = None, version: Optional[int] = None) -> dict:
        """Rows of one dataset (owner/name) with filters, checks, citation and CSV link."""
        return self.call("hub_get", {"dataset": dataset, "where": where, "from": start, "to": end,
                                     "limit": limit, "latest": latest, "v": version})

    def asks(self, q: Optional[str] = None, limit: int = 20) -> Any:
        """Data people want that nobody has published yet."""
        return self.call("hub_asks", {"q": q, "limit": limit})

    def csv_url(self, dataset: str, version: Optional[int] = None) -> str:
        """Download link of the whole dataset."""
        return f"{self.base_url}/hub/{dataset}.csv" + (f"?v={version}" if version else "")

    def read_csv(self, dataset: str, version: Optional[int] = None) -> Any:
        """The whole dataset as a pandas DataFrame (pip install askdatacenter[pandas])."""
        import io

        import pandas as pd

        r = self._http.get(self.csv_url(dataset, version))
        r.raise_for_status()
        return pd.read_csv(io.StringIO(r.text))
