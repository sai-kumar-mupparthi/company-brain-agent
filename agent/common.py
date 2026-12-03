"""Shared bits: model loading, system prompt, citation parsing."""
from __future__ import annotations

import os
import re

TODAY = "2026-12-01"

SYSTEM_PROMPT = f"""You are the internal assistant for Northwind Care, a healthcare SaaS company.
Today is {TODAY}.

Rules:
1. Answer ONLY from the information returned by your tools or given to you as context. Never use outside knowledge.
2. Cite every fact with its source id in square brackets, e.g. [ACC-101], [TKT-2001], [WIKI-401], [MSG-302], [PER-03].
   When you name a person or an account, cite the record where that name appears (the ticket, account, message or person record).
3. Many questions need several sources joined together (CRM accounts, tickets, Slack messages, wiki, people). Look up each part.
4. If two sources disagree, say so and cite both. Prefer written policy (WIKI) over chat, but mention the chat.
5. If the information is not in the sources, reply exactly: "I don't have that information in the company data." Do not guess, and cite nothing in that reply.
6. Be concise: a direct answer first, then the supporting facts.
"""

ABSTAIN_PHRASE = "i don't have that information"

# a citation is any source id inside square brackets: [ACC-101] or grouped [ACC-101, TKT-2001]
BRACKET_RE = re.compile(r"\[([^\[\]]+)\]")
ID_RE = re.compile(r"(?:ACC|TKT|MSG|WIKI|PER)-\d+")


def load_model():
    """Pick the chat model.
    Gemini (free key from aistudio.google.com): set GOOGLE_API_KEY and MODEL, pip install langchain-google-genai.
    OpenRouter: set OPENROUTER_API_KEY and MODEL=openai/gpt-4o-mini, pip install langchain-openai.
    Otherwise MODEL=openai:gpt-4o-mini (OPENAI_API_KEY) or another init_chat_model id.
    """
    if os.environ.get("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=os.environ.get("MODEL", "gemini-3.5-flash-lite"),
            google_api_key=os.environ["GOOGLE_API_KEY"],
            temperature=0,
        )

    if os.environ.get("OPENROUTER_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=os.environ.get("MODEL", "openai/gpt-4o-mini"),
            api_key=os.environ["OPENROUTER_API_KEY"],
            base_url="https://openrouter.ai/api/v1",
            temperature=0,
        )

    from langchain.chat_models import init_chat_model

    name = os.environ.get("MODEL", "openai:gpt-4o-mini")
    return init_chat_model(name, temperature=0)


def as_text(content) -> str:
    """Model replies can be a plain string or a list of parts (Gemini). Return plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for p in content:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict) and p.get("type") == "text":
                parts.append(p.get("text", ""))
        return "".join(parts)
    return str(content)


def citations(text: str) -> list[str]:
    found = set()
    for group in BRACKET_RE.findall(text or ""):
        found.update(ID_RE.findall(group))
    return sorted(found)