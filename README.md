# Company Brain Agent: cross-system answers with MCP tools, citations and evals

A small working prototype of an AI agent that answers questions about a company by pulling context from
**several systems at once** (CRM accounts, support tickets, Slack messages, wiki, people directory),
**cites every fact**, flags conflicting sources, says "I don't know" when the data isn't there, and is
measured by a deterministic **eval harness** against a plain RAG baseline.

All company data here is fictional ("Northwind Care", a healthcare SaaS company).

## Why

Agents in a real company work half-blind: the answer to "which renewals are at risk?" lives partly in the CRM,
partly in open tickets, partly in a wiki policy. A single vector search over everything rarely joins those pieces.
This prototype gives the agent typed tools over each system through an **MCP server**, then checks with evals
whether the answers are correct, grounded in what was cited, and consistent across runs.

## Architecture

```
question ──► LangGraph agent (tool-calling LLM, citation + abstain rules)
                 │  MCP (stdio)
                 ▼
         MCP server "northwind-company-brain"
          ├─ list_accounts / get_account   (CRM)
          ├─ search_tickets                (support)
          ├─ search_messages               (Slack)
          ├─ search_wiki                   (policies, incidents, release notes; TF-IDF)
          └─ find_people                   (org chart)
         every record returns a source_id ─► answer cites [ACC-101] [TKT-2001] [WIKI-401] ...

baseline: flat RAG = every record as a chunk, top-6 TF-IDF retrieval, one LLM call, same rules
```

## Eval design

15 hand-written cases (`eval/cases.json`): cross-system joins, multi-hop people lookups, decisions buried in chat,
an aggregation, policy + data questions, **a deliberate conflict between a wiki policy and a Slack message**,
and **two unanswerable questions** the agent must refuse.

Scoring is rule-based and claim-level (`eval/scoring.py`), no LLM judge:

| check | meaning |
|---|---|
| correct | every required fact present (accepted phrasings), no forbidden claim |
| grounded | each stated fact appears in a source the answer actually **cites** |
| valid citations | no invented source ids |
| tools used | the agent called the right tools for the question |
| abstain | unanswerable questions get "I don't have that information" and no citations |
| pass^k | a case counts only if it passes on **every** one of k runs (run-to-run noise) |

`python -m eval.test_scoring` proves the scorers work: hand-written correct answers pass all 15 cases, and five
common failure modes (wrong entity, uncited fact, invented source id, missing citation, guessing instead of
abstaining) all fail.

## Results

Model: `gemini-3.5-flash-lite` (Google AI Studio free tier). 15 cases x 1 trial each.

| metric | agent + MCP | flat RAG |
|---|---|---|
| pass@1 (overall) | **100** | 73.3 |
| correct facts | **100** | 73.3 |
| facts backed by cited source | 100 | 100 |
| no invented citations | 100 | 100 |
| must-cite recall | **100** | 93.3 |
| right tools used | 100 | 13.3 |
| median latency (s) | 13.3 | 0.7 |

**What the eval caught.** On the first run the agent got 93% of facts right but only 73% were backed by a cited source: it named the right person without citing the ticket that records the assignment, and it attached a citation to an "I don't know" answer. Tightening the citation rules in the shared system prompt (same prompt for both systems) took the agent to 15/15. The flat-RAG baseline still misses questions that need a hop from one record to another (for example, ticket -> assignee), which a single retrieval pass cannot follow.

**Caveats.** One trial per case on a small synthetic dataset; the baseline is deliberately simple (TF-IDF top-6). Run `python -m eval.run_eval --k 3` for pass^3, which measures run-to-run consistency.

## Run it

```bash
python -m venv .venv && .venv\Scripts\activate          # Windows  (source .venv/bin/activate on Mac/Linux)
pip install -r requirements.txt
pip install langchain-openai                             # or langchain-anthropic / langchain-aws

set OPENAI_API_KEY=sk-...                                # Windows cmd   (export ... on Mac/Linux)
set MODEL=openai:gpt-4o-mini

python -m eval.test_scoring                              # scorer sanity tests, no API calls
python -m agent.brain_agent "Which accounts renew before Feb 1 2027 and have an open P1?"
python -m eval.run_eval --k 3                            # agent vs baseline, writes results/RESULTS.md
```

OpenRouter: set `OPENROUTER_API_KEY` and `MODEL=openai/gpt-4o-mini` (any OpenRouter model id), with langchain-openai installed.
Gemini (free key from aistudio.google.com): `pip install langchain-google-genai`, set `GOOGLE_API_KEY` and `MODEL=gemini-3.5-flash-lite`.
Other models: `MODEL=anthropic:claude-haiku-4-5` (ANTHROPIC_API_KEY) or
`MODEL=bedrock_converse:<model-id>` (AWS credentials).

## Repo layout

```
data/      synthetic company data + build_data.py
server/    store.py (lookups, TF-IDF) and mcp_server.py (MCP tools)
agent/     brain_agent.py (LangGraph + MCP), baseline_rag.py, common.py (prompt, model, citations)
eval/      cases.json, scoring.py, run_eval.py, test_scoring.py
results/   RESULTS.md and runs.json after an eval run
```

## What I'd do next

- Swap TF-IDF for embeddings + reranking, and add an entity graph so joins don't depend on the model
- Add prompt-injection cases (a Slack message telling the agent to ignore its rules)
- Calibrate an LLM judge against these rule-based labels for open-ended questions

Built by Sai Kumar Mupparthi · ML Engineer · github.com/sai-kumar-mupparthi
