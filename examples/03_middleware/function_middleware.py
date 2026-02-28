"""Middleware — function-level logging.

Demonstrates using function middleware to log tool invocations
with timing information.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio
import logging

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")


async def main() -> None:
    from taskflow.config import create_client
    from taskflow.middleware.logging_middleware import logging_function_middleware
    from taskflow.tools.task_tools import create_task, list_tasks

    client = create_client()

    agent = client.as_agent(
        name="task-agent",
        instructions=(
            "You are a task management assistant. "
            "Use your tools to manage tasks."
        ),
        tools=[create_task, list_tasks],
        middleware=[logging_function_middleware],
    )

    print("=== Running agent with function logging middleware ===\n")
    response = await agent.run(
        "Create a task 'Review PR #42' with high priority, then list all tasks."
    )
    print(f"\n{response.text}")


if __name__ == "__main__":
    asyncio.run(main())
