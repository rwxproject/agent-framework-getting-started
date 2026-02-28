"""Phase 5 — Agent with MCP tool servers.

Connects to an MCP server (fetch) via stdio and exposes its tools to the
agent. The agent can then fetch web content as part of its responses.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from agent_framework import Agent

from taskflow.config import create_client
from taskflow.mcp import MCPManager

load_dotenv()

INSTRUCTIONS = """\
You are a research assistant. You have access to web-fetch tools via MCP.
Use them when the user asks you to look something up online.
"""


async def main() -> None:
    """Create an agent with MCP-provided tools."""
    client = create_client()

    # Connect to an MCP server — the "fetch" server can retrieve web content
    manager = MCPManager()

    # Add a fetch server if not already in config
    if not manager.get_tools():
        manager.add_stdio(
            name="fetch",
            command="uvx",
            args=["mcp-server-fetch"],
        )

    agent = Agent(
        client=client,
        name="mcp-research-agent",
        instructions=INSTRUCTIONS,
        tools=manager.get_tools(),
    )

    session = agent.create_session()

    print("--- Agent with MCP tools ---")
    result = await agent.run(
        "What tools do you have available? List them.",
        session=session,
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
