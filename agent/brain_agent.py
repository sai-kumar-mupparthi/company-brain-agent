"""LangGraph agent that answers cross-system questions through the MCP company-brain tools.

    python -m agent.brain_agent "Which accounts renew before Feb 1 2027 and have an open P1?"
"""
from __future__ import annotations

import asyncio
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.common import SYSTEM_PROMPT, as_text, citations, load_model  # noqa: E402


def _make_agent(model, tools):
    """Works with both langchain v1 (create_agent) and older langgraph (create_react_agent)."""
    try:
        from langchain.agents import create_agent

        return create_agent(model, tools, system_prompt=SYSTEM_PROMPT)
    except ImportError:
        from langgraph.prebuilt import create_react_agent

        return create_react_agent(model, tools, prompt=SYSTEM_PROMPT)


class BrainAgent:
    """Holds one MCP connection and one compiled graph; reuse it across many questions."""

    def __init__(self):
        self._agent = None

    async def setup(self):
        from langchain_mcp_adapters.client import MultiServerMCPClient

        client = MultiServerMCPClient(
            {
                "brain": {
                    "command": sys.executable,
                    "args": [str(ROOT / "server" / "mcp_server.py")],
                    "transport": "stdio",
                }
            }
        )
        tools = await client.get_tools()
        self._agent = _make_agent(load_model(), tools)
        return self

    async def ask(self, question: str) -> dict:
        result = await self._agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]},
            config={"recursion_limit": 25},
        )
        msgs = result["messages"]
        tool_calls = []
        for m in msgs:
            for tc in getattr(m, "tool_calls", None) or []:
                tool_calls.append({"name": tc["name"], "args": tc.get("args", {})})
        answer = as_text(msgs[-1].content)
        return {"answer": answer, "tool_calls": tool_calls, "citations": citations(answer)}


async def _main(q: str):
    agent = await BrainAgent().setup()
    out = await agent.ask(q)
    print(out["answer"])
    print("\nTools used:", [t["name"] for t in out["tool_calls"]])
    print("Citations:", out["citations"])


if __name__ == "__main__":
    asyncio.run(_main(" ".join(sys.argv[1:]) or "Who owns Lakeside Clinics and who is their manager?"))
