"""Tools — approval mode.

Demonstrates tools that require user approval before execution.
The ``approval_mode="always_require"`` flag causes the agent to emit
a ``user_input_request`` content item that the host application must handle.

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

    # Define a tool that always requires approval
    @tool(approval_mode="always_require")
    def dangerous_delete(
        task_id: Annotated[str, Field(description="ID of the task to permanently delete")],
    ) -> str:
        """Permanently delete a task. This action cannot be undone."""
        return f"Task {task_id} has been permanently deleted."

    client = create_client()
    agent = client.as_agent(
        name="task-agent",
        instructions="You are a task management assistant. Use tools when asked.",
        tools=[dangerous_delete],
    )

    print("=== Asking the agent to delete a task (requires approval) ===")
    response = await agent.run("Delete task abc123")

    # Check if there are user input requests (approval prompts)
    if response.user_input_requests:
        print("Agent is requesting approval for a tool call:")
        for request in response.user_input_requests:
            print(f"  Tool call pending approval: {request}")

        # In a real application you would present this to the user
        # and feed their decision back to the agent
        print("\n(In a real app, you would approve or deny here)")
    else:
        print(response.text)


if __name__ == "__main__":
    asyncio.run(main())
