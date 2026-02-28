"""Tools — error handling.

Demonstrates what happens when a tool raises an exception
and how the agent recovers gracefully.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio
from typing import Annotated

from dotenv import load_dotenv
from pydantic import Field

load_dotenv()


async def main() -> None:
    from agent_framework import tool

    from taskflow.config import create_client
    from taskflow.tools.task_tools import create_task, list_tasks

    # A tool that always fails — to demonstrate error handling
    @tool
    def flaky_tool(
        query: Annotated[str, Field(description="A search query")],
    ) -> str:
        """Search for tasks matching a query (this tool is intentionally broken)."""
        raise RuntimeError(f"Database connection failed while searching for: {query}")

    client = create_client()
    agent = client.as_agent(
        name="task-agent",
        instructions=(
            "You are a task management assistant. "
            "If a tool call fails, apologize and suggest an alternative approach. "
            "You have create_task, list_tasks, and flaky_tool available."
        ),
        tools=[create_task, list_tasks, flaky_tool],
    )

    # The agent will try flaky_tool, see the error, and respond gracefully
    print("=== Calling a tool that raises an exception ===")
    response = await agent.run("Search for tasks about testing")
    print(response.text)


if __name__ == "__main__":
    asyncio.run(main())
