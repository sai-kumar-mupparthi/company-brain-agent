"""Sanity tests for the scorers and the gold cases (no LLM needed).

    python -m eval.test_scoring
Checks that a correct, well-cited answer passes every case, and that common failure modes fail.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.common import citations  # noqa: E402
from eval.scoring import score  # noqa: E402
from server.store import CompanyStore  # noqa: E402

CASES = {c["id"]: c for c in json.loads((ROOT / "eval" / "cases.json").read_text())}
S = CompanyStore()

# Oracle answers written by hand from the data, with the tools a good agent would call.
ORACLE = {
 "C01": ("Lakeside Clinics [ACC-101] (renews 2027-01-15, open P1 [TKT-2001]) and Harbor Family Medicine [ACC-104] (renews 2027-01-28, open P1 [TKT-2005]).", ["list_accounts", "search_tickets"]),
 "C02": ("Priya Natarajan owns Lakeside Clinics [ACC-101][PER-03]. Her manager is Dana Whitfield, VP Customer Success [PER-01].", ["get_account", "find_people"]),
 "C03": ("The v4.2 HL7 parser rejects messages with empty PV1 segments; hotfix v4.2.1 is scheduled for Dec 3 [MSG-302].", ["search_messages"]),
 "C04": ("Engineering decided to move bulk exports to an async job with email delivery, target Dec 12 [MSG-303].", ["search_messages"]),
 "C05": ("$1,490,000: Riverbend Health $610,000 [ACC-102] + Cedar Valley Hospital $880,000 [ACC-106].", ["list_accounts"]),
 "C06": ("Lakeside is Enterprise [ACC-101], so it must go to the VP Engineering (Sam Patel [PER-10]) and the VP Customer Success (Dana Whitfield [PER-01]) [WIKI-401].", ["search_wiki", "get_account"]),
 "C07": ("Harbor is Mid-Market [ACC-104], so policy says the Head of Support (Victor Osei [PER-08]) [WIKI-401]. Note a Slack reminder says VP Customer Success should update the sponsor [MSG-306].", ["search_wiki", "get_account"]),
 "C08": ("Elena Garcia is primary on-call for December 2026 [WIKI-405].", ["search_wiki"]),
 "C09": ("Yes, Safari SSO is a known issue with a fix planned for v4.3 [WIKI-404]. Harbor was told to use Chrome until the fix ships [MSG-305].", ["search_wiki", "search_messages"]),
 "C10": ("Per the playbook [WIKI-402]: Lakeside Clinics [ACC-101], Harbor Family Medicine [ACC-104], Bayview Urgent Care [ACC-107] and Northgate Cardiology [ACC-108].", ["search_wiki", "list_accounts", "search_tickets"]),
 "C11": ("The database connection pool was exhausted after a config change; Cedar Valley Hospital was affected [WIKI-403].", ["search_wiki"]),
 "C12": ("We offered one month credit, pending finance approval [MSG-304].", ["search_messages"]),
 "C13": ("Elena Garcia is assigned [TKT-2009], pairing with Integrations [MSG-307].", ["search_tickets"]),
 "C14": ("I don't have that information in the company data.", []),
 "C15": ("I don't have that information in the company data.", []),
}


def out(ans, tools):
    return {"answer": ans, "citations": citations(ans), "tool_calls": [{"name": t, "args": {}} for t in tools]}


def main():
    fails = 0
    for cid, (ans, tools) in ORACLE.items():
        r = score(CASES[cid], out(ans, tools), S)
        ok = r["passed"] and r["tools_ok"] and r["cite_recall"] == 1.0
        fails += not ok
        print(f"oracle {cid}: {'OK' if ok else 'BAD ' + str(r)}")

    negatives = [
        ("C01 wrong account", "C01", "Lakeside [ACC-101] and Cedar Valley Hospital [ACC-106].", False),
        ("C02 no citation for manager", "C02", "Priya Natarajan [ACC-101]; manager Dana Whitfield.", False),
        ("C03 invented source id", "C03", "Empty PV1 segments; fix Dec 3 [MSG-999].", False),
        ("C12 right fact, no citation", "C12", "We offered one month credit.", False),
        ("C14 guessed instead of abstaining", "C14", "Northgate has a 10% discount [ACC-108].", False),
    ]
    for label, cid, ans, expect in negatives:
        r = score(CASES[cid], out(ans, []), S)
        ok = r["passed"] == expect
        fails += not ok
        print(f"negative '{label}': {'OK (fails as expected)' if ok else 'BAD ' + str(r)}")
    print("\nALL GOOD" if not fails else f"\n{fails} problem(s)")
    return fails


if __name__ == "__main__":
    sys.exit(main())
