# llama-index-tools-askdatacenter

LlamaIndex tools for [askdatacenter.com](https://askdatacenter.com): let an agent search and read free public
datasets (BLS, Census, Fed, Eurostat, World Bank and more), with a citation for every version. No key needed.

```
pip install llama-index-tools-askdatacenter
```

```python
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.tools.askdatacenter import AskDatacenterToolSpec

tools = AskDatacenterToolSpec().to_tool_list()   # search_datasets, get_dataset
agent = FunctionAgent(tools=tools, llm=llm)
await agent.run("What is the latest US unemployment rate? Cite the source.")
```

- `search_datasets(query, limit)`: datasets matching plain words (title, summary, source, columns, CSV link).
- `get_dataset(dataset, where, start, end, latest, limit)`: rows of one dataset with checks and its citation.
