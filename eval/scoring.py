"""Deterministic, claim-level scorers. No LLM judge: every check is a rule you can read.

Per answer we score:
- correct        every required fact is present (any accepted phrasing) and no forbidden claim appears
- grounded       every required fact that the answer states also appears in at least one source it CITES
                 (a fact stated without a supporting citation fails, even if it happens to be true)
- valid_cites    every citation points at a record that actually exists (no invented source ids)
- cite_recall    share of the must-cite sources that the answer cites
- tools_ok       the agent called the expected tools (one per group; alternatives allowed)
- abstain_ok     for unanswerable questions: says it doesn't know and cites nothing
- passed         correct and grounded and valid_cites (or abstain_ok for abstain cases)
"""
from __future__ import annotations

from agent.common import ABSTAIN_PHRASE


def _norm(s: str) -> str:
    return " ".join((s or "").lower().replace("’", "'").split())


def score(case: dict, out: dict, store) -> dict:
    ans = _norm(out.get("answer", ""))
    cites = out.get("citations", [])
    called = {t["name"] for t in out.get("tool_calls", [])}
    known = store.all_source_ids()

    valid_cites = all(c in known for c in cites)
    cited_text = _norm(" ".join(store.source_text(c) for c in cites if c in known))

    if case.get("should_abstain"):
        abstain_ok = ABSTAIN_PHRASE in ans and not cites
        return {"correct": abstain_ok, "grounded": abstain_ok, "valid_cites": valid_cites,
                "cite_recall": 1.0, "tools_ok": True, "abstain_ok": abstain_ok,
                "passed": abstain_ok, "missing": [] if abstain_ok else ["did not abstain cleanly"]}

    missing, ungrounded = [], []
    for group in case.get("must_include", []):
        hit = next((p for p in group if _norm(p) in ans), None)
        if hit is None:
            missing.append(group[0])
            continue
        if not case.get("computed") and not any(_norm(p) in cited_text for p in group):
            ungrounded.append(hit)
    forbidden_hits = [f for f in case.get("forbidden", []) if _norm(f) in ans]

    must_cite = case.get("must_cite", [])
    cite_recall = (sum(c in cites for c in must_cite) / len(must_cite)) if must_cite else 1.0
    tools_ok = all(any(t in called for t in grp) for grp in case.get("expected_tools", []))

    correct = not missing and not forbidden_hits
    grounded = not ungrounded
    return {
        "correct": correct,
        "grounded": grounded,
        "valid_cites": valid_cites,
        "cite_recall": round(cite_recall, 2),
        "tools_ok": tools_ok,
        "abstain_ok": None,
        "passed": correct and grounded and valid_cites,
        "missing": missing + [f"FORBIDDEN:{f}" for f in forbidden_hits] + [f"UNGROUNDED:{u}" for u in ungrounded],
    }
