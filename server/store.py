"""In-memory 'company brain' store over the synthetic Northwind Care data.

Every record returned carries a `source_id` so the agent can cite it and the
eval can check that each citation points at a real record.
"""
from __future__ import annotations

import json
import pathlib
import re
from datetime import date

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


def _load(name: str) -> list[dict]:
    return json.loads((DATA / name).read_text())


class CompanyStore:
    def __init__(self) -> None:
        self.people = {p["id"]: p for p in _load("people.json")}
        self.accounts = {a["id"]: a for a in _load("accounts.json")}
        self.tickets = {t["id"]: t for t in _load("tickets.json")}
        self.messages = {m["id"]: m for m in _load("messages.json")}
        self.wiki: dict[str, dict] = {}
        for f in sorted((DATA / "wiki").glob("*.md")):
            doc_id = f.name.split("_")[0]
            text = f.read_text()
            self.wiki[doc_id] = {"id": doc_id, "title": text.splitlines()[0].lstrip("# ").strip(), "text": text}
        self._wiki_ids = list(self.wiki)
        self._vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self._wiki_mat = self._vec.fit_transform([self.wiki[i]["text"] for i in self._wiki_ids])

    # ---------- helpers ----------
    def _person_name(self, pid: str | None) -> str | None:
        return self.people[pid]["name"] if pid and pid in self.people else None

    def all_source_ids(self) -> set[str]:
        return set(self.people) | set(self.accounts) | set(self.tickets) | set(self.messages) | set(self.wiki)

    def source_text(self, source_id: str) -> str:
        """Flattened text of one record (used by the groundedness check)."""
        for table in (self.people, self.accounts, self.tickets, self.messages):
            if source_id in table:
                rec = dict(table[source_id])
                # include resolved names, exactly as the tools return them to the agent
                for key in ("owner", "assignee", "author", "manager"):
                    if rec.get(key):
                        rec[f"{key}_name"] = self._person_name(rec[key])
                if rec.get("account_id") in self.accounts:
                    rec["account_name"] = self.accounts[rec["account_id"]]["name"]
                return json.dumps(rec)
        if source_id in self.wiki:
            return self.wiki[source_id]["text"]
        return ""

    # ---------- tools ----------
    def find_people(self, query: str) -> list[dict]:
        q = query.lower()
        out = []
        for p in self.people.values():
            if q in p["name"].lower() or q in p["role"].lower() or q in p["team"].lower():
                out.append({**p, "manager_name": self._person_name(p["manager"]), "source_id": p["id"]})
        return out

    def get_account(self, name_or_id: str) -> dict | None:
        key = name_or_id.lower().strip()
        for a in self.accounts.values():
            if key in (a["id"].lower(), a["name"].lower()) or key in a["name"].lower():
                return {**a, "owner_name": self._person_name(a["owner"]), "source_id": a["id"]}
        return None

    def list_accounts(self, tier: str | None = None, health: str | None = None,
                      renewal_before: str | None = None) -> list[dict]:
        out = []
        for a in self.accounts.values():
            if tier and a["tier"].lower() != tier.lower():
                continue
            if health and a["health"].lower() != health.lower():
                continue
            if renewal_before and date.fromisoformat(a["renewal_date"]) >= date.fromisoformat(renewal_before):
                continue
            out.append({**a, "owner_name": self._person_name(a["owner"]), "source_id": a["id"]})
        return out

    def search_tickets(self, account_id: str | None = None, priority: str | None = None,
                       status: str | None = None) -> list[dict]:
        out = []
        for t in self.tickets.values():
            if account_id and t["account_id"] != account_id:
                continue
            if priority and t["priority"].lower() != priority.lower():
                continue
            if status and t["status"].lower() != status.lower():
                continue
            out.append({**t, "assignee_name": self._person_name(t["assignee"]),
                        "account_name": self.accounts[t["account_id"]]["name"], "source_id": t["id"]})
        return out

    def search_messages(self, query: str | None = None, account_id: str | None = None,
                        channel: str | None = None) -> list[dict]:
        terms = [w for w in re.findall(r"\w+", (query or "").lower()) if len(w) > 2]
        out = []
        for m in self.messages.values():
            if account_id and m["account_id"] != account_id:
                continue
            if channel and m["channel"] != channel:
                continue
            if terms and not any(w in m["text"].lower() for w in terms):
                continue
            out.append({**m, "author_name": self._person_name(m["author"]), "source_id": m["id"]})
        return out

    def search_wiki(self, query: str, k: int = 3) -> list[dict]:
        sims = cosine_similarity(self._vec.transform([query]), self._wiki_mat)[0]
        ranked = sorted(zip(self._wiki_ids, sims), key=lambda x: -x[1])[:k]
        return [{"source_id": i, "title": self.wiki[i]["title"], "score": round(float(s), 3),
                 "text": self.wiki[i]["text"]} for i, s in ranked if s > 0]


if __name__ == "__main__":
    s = CompanyStore()
    print(s.get_account("Lakeside"))
    print(s.list_accounts(renewal_before="2027-02-01"))
    print(s.search_tickets(priority="P1", status="open"))
    print([w["source_id"] for w in s.search_wiki("P1 escalation enterprise 24 hours")])
