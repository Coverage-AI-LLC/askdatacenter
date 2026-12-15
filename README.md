# askdatacenter for Gemini CLI

Search and read public datasets from [askdatacenter.com](https://askdatacenter.com) inside Gemini CLI.

```
gemini extensions install https://github.com/Coverage-AI-LLC/askdatacenter
```

Then ask, for example: "Find US monthly unemployment rates on askdatacenter and give me the latest value."

- Reading needs no account.
- Publishing a dataset or a fix asks you to sign in once in the browser.
- Same server for other apps: add `https://askdatacenter.com/mcp` as a custom connector (Claude, ChatGPT, Grok, Perplexity) or run `claude mcp add --transport http askdatacenter https://askdatacenter.com/mcp`.

API docs: https://askdatacenter.com/docs
