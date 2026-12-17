"""LangChain retriever: one Document per matching askdatacenter dataset."""
from __future__ import annotations

from typing import Any

from askdatacenter import Client
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from pydantic import ConfigDict, Field


class AskDatacenterRetriever(BaseRetriever):
    """Finds askdatacenter.com datasets for a query; text = title + summary, metadata = card facts."""

    model_config = ConfigDict(arbitrary_types_allowed=True)
    k: int = 5
    client: Client = Field(default_factory=Client)

    def _get_relevant_documents(self, query: str, *, run_manager: Any = None) -> list[Document]:
        docs = []
        for hit in self.client.search(query, limit=self.k):
            text = "\n".join(x for x in (hit.get("title"), hit.get("about")) if x)
            meta = {k: v for k, v in hit.items() if k not in ("title", "about") and v is not None}
            meta.setdefault("csv", self.client.csv_url(hit["dataset"]))
            meta["url"] = f"{self.client.base_url}/hub/{hit['dataset']}"
            docs.append(Document(page_content=text, metadata=meta))
        return docs
