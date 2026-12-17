# langchain-askdatacenter

LangChain integration for [askdatacenter.com](https://askdatacenter.com): let an agent search and read free public
datasets (BLS, Census, Fed, Eurostat, World Bank and more), with a citation for every version. No key needed.

```
pip install langchain-askdatacenter
```

## Tools

```python
from langchain_askdatacenter import AskDatacenterToolkit

tools = AskDatacenterToolkit().get_tools()   # askdatacenter_search, askdatacenter_get_dataset
```

```python
from langchain.agents import create_agent

agent = create_agent("anthropic:claude-sonnet-4-5", tools)
agent.invoke({"messages": [("user", "What is the latest US unemployment rate? Cite the source.")]})
```

- `AskDatacenterSearch`: datasets matching plain words (title, about, source, rows, columns, CSV link).
- `AskDatacenterGetDataset`: rows of one dataset, filtered by column values and date range, with its citation.

## Retriever

```python
from langchain_askdatacenter import AskDatacenterRetriever

docs = AskDatacenterRetriever(k=5).invoke("rent burden by state")
docs[0].metadata["dataset"], docs[0].metadata["csv"]
```

Each document is one dataset card: title + summary as text; dataset id, source, licence, rows, columns and CSV link
as metadata.
