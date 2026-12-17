"""AskDatacenterToolSpec: search askdatacenter datasets and read their rows."""
from __future__ import annotations

from typing import Any, Optional

from askdatacenter import Client
from llama_index.core.tools.tool_spec.base import BaseToolSpec


class AskDatacenterToolSpec(BaseToolSpec):
    """Free public datasets from askdatacenter.com (no key needed)."""

    spec_functions = ["search_datasets", "get_dataset"]

    def __init__(self, client: Optional[Client] = None) -> None:
        self.client = client or Client()

    def search_datasets(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search free public datasets on askdatacenter.com (official statistics: jobs, prices, rents,
        population, trade, energy, crime, health, by country, state, county or city).

        Args:
            query: plain words, e.g. 'us unemployment rate by state'.
            limit: number of datasets to return, 1-100.

        Returns dataset ids (owner/name), titles, summaries, sources, columns and CSV links, best match first.
        """
        return self.client.search(query, limit=limit)

    def get_dataset(self, dataset: str, where: Optional[dict[str, str]] = None, start: Optional[str] = None,
                    end: Optional[str] = None, latest: Optional[bool] = None, limit: int = 100) -> dict[str, Any]:
        """Read rows of one askdatacenter.com dataset.

        Args:
            dataset: dataset id owner/name, from search_datasets.
            where: {column: value}; a comma list means any of, e.g. {"state": "Ohio,Texas"}.
            start: first date kept, YYYY-MM or YYYY-MM-DD.
            end: last date kept, YYYY-MM or YYYY-MM-DD.
            latest: true = only the newest row per where value.
            limit: rows to return, 1-5000.

        Returns columns, rows, data checks, the CSV link and a citation to quote.
        """
        return self.client.get(dataset, where=where, start=start, end=end, latest=latest, limit=limit)
