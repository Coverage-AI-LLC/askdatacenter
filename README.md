# askdatacenter for Gemini CLI
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-coverage-ai-llc-askdatacenter-fec8895f/badge.svg)](https://www.tensorblock.co/mcp/servers/github-coverage-ai-llc-askdatacenter-fec8895f)


Search and read public datasets from [askdatacenter.com](https://askdatacenter.com) inside Gemini CLI.

```
gemini extensions install https://github.com/Coverage-AI-LLC/askdatacenter
```

Then ask, for example: "Find US monthly unemployment rates on askdatacenter and give me the latest value."

- Reading needs no account.
- Publishing a dataset or a fix asks you to sign in once in the browser.
- Same server for other apps: add `https://askdatacenter.com/mcp` as a custom connector (Claude, ChatGPT, Grok, Perplexity) or run `claude mcp add --transport http askdatacenter https://askdatacenter.com/mcp`.

## Python, LangChain, LlamaIndex

```
pip install askdatacenter                    # plain Python client (search, get, read_csv)
pip install langchain-askdatacenter          # LangChain tools + retriever
pip install llama-index-tools-askdatacenter  # LlamaIndex tool spec
```

Code and examples: [python/](python/).

API docs: https://askdatacenter.com/docs
