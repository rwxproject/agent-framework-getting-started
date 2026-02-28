"""Phase 5 — Exposing an agent as an MCP server.

Shows the concept of making an agent's capabilities available to other
tools and agents via the Model Context Protocol.

Note: This is a conceptual example. The actual MCP server implementation
depends on the agent_framework's MCP server capabilities.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from agent_framework import Agent, tool

from taskflow.config import create_client

load_dotenv()


@tool
def create_task(title: str, priority: str = "medium") -> str:
    """Create a new task in the task management system.

    Args:
        title: The task title.
        priority: Priority level (low, medium, high, critical).

    Returns:
        Confirmation message with task ID.
    """
    # In a real implementation, this would persist the task
    return f"Created task: '{title}' with priority {priority} (id: task-001)"


@tool
def list_tasks() -> str:
    """List all current tasks.

    Returns:
        Formatted list of tasks.
    """
    # In a real implementation, this would read from storage
    return (
        "Current tasks:\n"
        "- [TODO] (high) Design API schema\n"
        "- [IN_PROGRESS] (medium) Write documentation\n"
        "- [DONE] (low) Set up repository"
    )


INSTRUCTIONS = """\
You are a task management agent. You can create and list tasks.
You are exposed as an MCP server so other agents can use your
capabilities as tools.
"""


async def main() -> None:
    """Demonstrate an agent whose tools could be exposed via MCP.

    In production, you would wrap this agent with the framework's MCP
    server adapter to serve it over stdio or HTTP:

        from agent_framework import MCPServerAdapter
        server = MCPServerAdapter(agent=agent)
        server.serve_stdio()
    """
    client = create_client()

    agent = Agent(
        client=client,
        name="task-mcp-server-agent",
        instructions=INSTRUCTIONS,
        tools=[create_task, list_tasks],
    )

    session = agent.create_session()

    # Show the agent working locally (same tools would be exposed via MCP)
    print("--- Agent as MCP Server (local demo) ---")
    result = await agent.run(
        "Create a task called 'Review pull request #42' with high priority, "
        "then list all tasks.",
        session=session,
    )
    print(result)

    print("\n--- MCP Server Concept ---")
    print(
        "To serve this agent via MCP, wrap it with an MCP server adapter.\n"
        "Other agents or tools can then call create_task and list_tasks\n"
        "as MCP tool invocations over stdio or HTTP."
    )


if __name__ == "__main__":
    asyncio.run(main())
