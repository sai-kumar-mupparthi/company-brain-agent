# Eval results (15 cases x 1 trials, model: gemini-3.5-flash-lite)

| metric | agent+MCP | flat RAG |
|---|---|---|
| pass@1 (overall) | 100 | 73.3 |
| pass^1 (passes every run) | 100 | 73.3 |
| correct facts | 100 | 73.3 |
| facts backed by cited source | 100 | 100 |
| no invented citations | 100 | 100 |
| must-cite recall | 100.0 | 93.3 |
| right tools used | 100 | 13.3 |
| median latency (s) | 13.26 | 0.71 |

## Failures

- **flat RAG C01 (trial 0)**: Lakeside; Harbor
- **flat RAG C02 (trial 0)**: Dana Whitfield
- **flat RAG C09 (trial 0)**: v4.3
- **flat RAG C13 (trial 0)**: Elena Garcia
