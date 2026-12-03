"""Baseline: plain 'flat RAG'. Every record is a text chunk; retrieve top-k by TF-IDF,
stuff them into one prompt, answer in a single LLM call. Same model, same rules, no tools.

This is what most 'chat with your company data' prototypes do. The eval compares it with the agent.
"""
from __future__ import annotations

import json
import pathlib
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.common import SYSTEM_PROMPT, as_text, citations, load_model  # noqa: E402
from server.store import CompanyStore  # noqa: E402


class FlatRAG:
    def __init__(self, k: int = 6):
        s = CompanyStore()
        self.k = k
        self.chunks = []  # (source_id, text)
        for table in (s.people, s.accounts, s.tickets, s.messages):
            for sid, rec in table.items():
                self.chunks.append((sid, json.dumps(rec)))
        for sid, doc in s.wiki.items():
            self.chunks.append((sid, doc["text"]))
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.mat = self.vec.fit_transform([t for _, t in self.chunks])
        self.model = None

    def retrieve(self, q: str) -> list[tuple[str, str]]:
        sims = cosine_similarity(self.vec.transform([q]), self.mat)[0]
        idx = sims.argsort()[::-1][: self.k]
        return [self.chunks[i] for i in idx]

    async def setup(self):
        self.model = load_model()
        return self

    async def ask(self, question: str) -> dict:
        ctx = "\n\n".join(f"[{sid}] {txt}" for sid, txt in self.retrieve(question))
        msg = await self.model.ainvoke(
            [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"},
            ]
        )
        answer = as_text(msg.content)
        return {"answer": answer, "tool_calls": [], "citations": citations(answer)}
