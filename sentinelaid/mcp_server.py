"""sentinelaid as an MCP server, so other agents and MCP clients can use its tools.

    python -m sentinelaid.mcp_server

Tools are read from sentinelaid's own commands (sentinelaid.brief_cli); commands that serve,
send, publish or delete are not offered. See agent_mcp.py.
"""

from __future__ import annotations

from .agent_mcp import serve, tools_for

ENTRIES = ["sentinelaid.brief_cli:main"]
NAME = "sentinelaid"
VERSION = "0.1.0"


def main() -> None:
    serve(NAME, VERSION, ENTRIES[0], tools_for(ENTRIES))


if __name__ == "__main__":
    main()
