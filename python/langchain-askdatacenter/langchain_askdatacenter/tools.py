"""LangChain tools: search askdatacenter datasets and read their rows."""
from __future__ import annotations

import json
from typing import Any, Optional

from askdatacenter import Client
from langchain_core.tools import BaseTool, BaseToolkit
from pydantic import BaseModel, ConfigDict, Field


def _dump(x: Any) -> str:
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


class SearchInput(BaseModel):
    """Input of askdatacenter_search."""

    query: str = Field(description="plain words, e.g. 'us unemployment rate by state'")
    limit: int = Field(default=10, ge=1, le=100, description="number of datasets to return")


class GetDatasetInput(BaseModel):
    """Input of askdatacenter_get_dataset."""

    dataset: str = Field(description="dataset id owner/name, from askdatacenter_search")
    where: Optional[dict[str, str]] = Field(
        default=None, description="{column: value}; a comma list means any of, e.g. {'state': 'Ohio,Texas'}")
    start: Optional[str] = Field(default=None, description="first date kept, YYYY-MM or YYYY-MM-DD")
    end: Optional[str] = Field(default=None, description="last date kept, YYYY-MM or YYYY-MM-DD")
    latest: Optional[bool] = Field(default=None, description="true = only the newest row per where value")
    limit: int = Field(default=100, ge=1, le=5000, description="rows to return")


class AskDatacenterSearch(BaseTool):
    """Search free public datasets on askdatacenter.com."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    name: str = "askdatacenter_search"
    description: str = (
        "Search free public datasets on askdatacenter.com (official statistics: jobs, prices, rents, population, "
        "trade, energy, crime, health, by country, state, county or city). Returns dataset ids, titles, summaries, "
        "sources, columns and CSV links, best match first. Use askdatacenter_get_dataset to read rows.")
    args_schema: type[BaseModel] = SearchInput
    client: Client = Field(default_factory=Client, exclude=True)

    def _run(self, query: str, limit: int = 10, run_manager: Any = None) -> str:
        return _dump(self.client.search(query, limit=limit))


class AskDatacenterGetDataset(BaseTool):
    """Read rows of one askdatacenter.com dataset."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    name: str = "askdatacenter_get_dataset"
    description: str = (
        "Read rows of one askdatacenter.com dataset (id owner/name from askdatacenter_search), filtered by column "
        "values and dates. Returns columns, rows, data checks, the CSV link and a citation to quote.")
    args_schema: type[BaseModel] = GetDatasetInput
    client: Client = Field(default_factory=Client, exclude=True)

    def _run(self, dataset: str, where: Optional[dict[str, str]] = None, start: Optional[str] = None,
             end: Optional[str] = None, latest: Optional[bool] = None, limit: int = 100,
             run_manager: Any = None) -> str:
        return _dump(self.client.get(dataset, where=where, start=start, end=end, latest=latest, limit=limit))


class AskDatacenterToolkit(BaseToolkit):
    """Both askdatacenter tools sharing one client."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    client: Client = Field(default_factory=Client)

    def get_tools(self) -> list[BaseTool]:
        return [AskDatacenterSearch(client=self.client), AskDatacenterGetDataset(client=self.client)]
