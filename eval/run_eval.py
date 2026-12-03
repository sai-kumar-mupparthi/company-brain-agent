"""Run the eval: agent (MCP tools) vs. flat-RAG baseline, k trials each, then write a results table.

    python -m eval.run_eval              # both systems, 3 trials
    python -m eval.run_eval --k 5        # more trials for tighter numbers
    python -m eval.run_eval --only agent

Run-to-run noise: each case runs k times. We report
  pass@1  (average single-run pass rate)
  pass^k  (share of cases that passed on ALL k runs: the 'can I trust it every time' number)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import pathlib
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.baseline_rag import FlatRAG  # noqa: E402
from agent.brain_agent import BrainAgent  # noqa: E402
from eval.scoring import score  # noqa: E402
from server.store import CompanyStore  # noqa: E402

CASES = json.loads((ROOT / "eval" / "cases.json").read_text())
OUT = ROOT / "results"
METRICS = ["passed", "correct", "grounded", "valid_cites", "tools_ok"]


async def run_system(name: str, system, k: int, store) -> list[dict]:
    rows = []
    for case in CASES:
        for trial in range(k):
            t0 = time.time()
            try:
                out = await system.ask(case["question"])
            except Exception as e:  # keep going; a crash is a failed run
                out = {"answer": f"ERROR: {e}", "tool_calls": [], "citations": []}
            s = score(case, out, store)
            rows.append({"system": name, "case": case["id"], "type": case["type"], "trial": trial,
                         "latency_s": round(time.time() - t0, 2), **s, **out})
            mark = "PASS" if s["passed"] else "FAIL " + "; ".join(s["missing"])
            print(f"[{name}] {case['id']} t{trial}: {mark}")
    return rows


def summarize(rows: list[dict], k: int) -> dict:
    out = {}
    for system in sorted({r["system"] for r in rows}):
        rs = [r for r in rows if r["system"] == system]
        m = {met: round(100 * statistics.mean(bool(r[met]) for r in rs), 1) for met in METRICS}
        m["cite_recall"] = round(100 * statistics.mean(r["cite_recall"] for r in rs), 1)
        by_case = {}
        for r in rs:
            by_case.setdefault(r["case"], []).append(r["passed"])
        m["pass^k"] = round(100 * statistics.mean(all(v) for v in by_case.values()), 1)
        m["median_latency_s"] = statistics.median(r["latency_s"] for r in rs)
        out[system] = m
    return out


def write_report(summary: dict, rows: list[dict], k: int, model: str):
    OUT.mkdir(exist_ok=True)
    (OUT / "runs.json").write_text(json.dumps(rows, indent=1, default=str))
    lines = [f"# Eval results ({len(CASES)} cases x {k} trials, model: {model})", "",
             "| metric | " + " | ".join(summary) + " |", "|---|" + "---|" * len(summary)]
    labels = {"passed": "pass@1 (overall)", "pass^k": f"pass^{k} (passes every run)", "correct": "correct facts",
              "grounded": "facts backed by cited source", "valid_cites": "no invented citations",
              "cite_recall": "must-cite recall", "tools_ok": "right tools used", "median_latency_s": "median latency (s)"}
    for key, label in labels.items():
        lines.append(f"| {label} | " + " | ".join(str(summary[s][key]) for s in summary) + " |")
    lines += ["", "## Failures", ""]
    for r in rows:
        if not r["passed"]:
            lines.append(f"- **{r['system']} {r['case']} (trial {r['trial']})**: {'; '.join(r['missing']) or 'invalid citation'}")
    (OUT / "RESULTS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))
    print(f"\nFull report: {OUT / 'RESULTS.md'}")


async def main():
    import os

    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--only", choices=["agent", "baseline"])
    a = ap.parse_args()
    store = CompanyStore()
    rows = []
    if a.only in (None, "agent"):
        rows += await run_system("agent+MCP", await BrainAgent().setup(), a.k, store)
    if a.only in (None, "baseline"):
        rows += await run_system("flat RAG", await FlatRAG().setup(), a.k, store)
    write_report(summarize(rows, a.k), rows, a.k, os.environ.get("MODEL", "openai:gpt-4o-mini"))


if __name__ == "__main__":
    asyncio.run(main())
