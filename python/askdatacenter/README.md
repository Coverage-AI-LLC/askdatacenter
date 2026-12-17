# askdatacenter

Python client for [askdatacenter.com](https://askdatacenter.com): search and read free public datasets
(US and world statistics: BLS, Census, Fed, Eurostat, World Bank and more). No account or key needed to read.

```
pip install askdatacenter            # add [pandas] for read_csv
```

```python
from askdatacenter import Client

adc = Client()
hits = adc.search("us unemployment rate", limit=5)
print(hits[0]["dataset"], hits[0]["title"])

data = adc.get(hits[0]["dataset"], start="2024-01", limit=50)
print(data["columns"], data["rows"][:3])
print(data["cite"]["text"])          # how to cite this version

df = adc.read_csv(hits[0]["dataset"])  # whole dataset as a pandas DataFrame
```

- `search(q, limit)`: datasets matching plain words, best first (title, about, source, rows, columns, CSV link).
- `get(dataset, where=, start=, end=, limit=, latest=)`: rows of one dataset with filters, checks and citation.
- `read_csv(dataset)`: the whole file as a DataFrame.
- `asks(q)`: data people want that nobody has published yet.

Same data for agents: [LangChain](../langchain-askdatacenter), [LlamaIndex](../llama-index-tools-askdatacenter),
or MCP at `https://askdatacenter.com/mcp`.
