"""MCP server exposing the company-brain tools.

Run standalone (stdio):  python -m server.mcp_server
The LangGraph agent starts it automatically through langchain-mcp-adapters.
"""
from __future__ import annotations

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

try:  # mcp >= 2.0
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server

from server.store import CompanyStore

store = CompanyStore()
mcp = _Server("northwind-company-brain")


def _j(obj) -> str:
    return json.dumps(obj, indent=1)


@mcp.tool()
def find_people(query: str) -> str:
    """Find employees by name, role or team (e.g. 'VP Engineering', 'Support'). Returns manager names too."""
    return _j(store.find_people(query))


@mcp.tool()
def get_account(name_or_id: str) -> str:
    """Look up one customer account (CRM) by name or ACC- id: tier, ARR, renewal date, owner, health."""
    return _j(store.get_account(name_or_id))


@mcp.tool()
def list_accounts(tier: str | None = None, health: str | None = None, renewal_before: str | None = None) -> str:
    """List customer accounts, optionally filtered by tier (Enterprise/Mid-Market/SMB),
    health ('healthy', 'at risk', 'churn risk') and renewal_before (ISO date, exclusive)."""
    return _j(store.list_accounts(tier, health, renewal_before))


@mcp.tool()
def search_tickets(account_id: str | None = None, priority: str | None = None, status: str | None = None) -> str:
    """Search support tickets by account_id (ACC-...), priority (P1/P2/P3) and status (open/closed)."""
    return _j(store.search_tickets(account_id, priority, status))


@mcp.tool()
def search_messages(query: str | None = None, account_id: str | None = None, channel: str | None = None) -> str:
    """Search internal Slack messages by keywords, account_id or channel. Use for decisions, root causes, context."""
    return _j(store.search_messages(query, account_id, channel))


@mcp.tool()
def search_wiki(query: str, k: int = 3) -> str:
    """Semantic search over internal wiki pages (policies, playbooks, incidents, release notes)."""
    return _j(store.search_wiki(query, k))


if __name__ == "__main__":
    mcp.run()
