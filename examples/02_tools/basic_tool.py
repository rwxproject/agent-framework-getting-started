"""Tools — basic usage.

Demonstrates creating an agent with task management tools
and letting the LLM call them automatically.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from taskflow.config import create_client
    from taskflow.tools.task_tools import create_task, list_tasks

    client = create_client()

    agent = client.as_agent(
        name="task-agent",
        instructions=(
            "You are a task management assistant. "
            "Use the provided tools to manage tasks. "
            "After creating tasks, confirm what was created."
        ),
        tools=[create_task, list_tasks],
    )

    # Ask the agent to create a task — it will call create_task automatically
    print("=== Creating a task ===")
    response = await agent.run("Create a task called 'Write unit tests' with high priority")
    print(response.text)

    # Ask the agent to list tasks — it will call list_tasks automatically
    print("\n=== Listing tasks ===")
    response = await agent.run("Show me all my tasks")
    print(response.text)


if __name__ == "__main__":
    asyncio.run(main())
