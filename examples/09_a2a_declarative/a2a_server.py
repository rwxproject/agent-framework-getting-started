"""A2A Server — expose a TaskFlow agent via the A2A protocol.

Demonstrates creating and starting an A2A server that exposes
a task management agent for inter-agent communication.

Usage:
    uv run python examples/09_a2a_declarative/a2a_server.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.a2a.server import create_a2a_server
from taskflow.agents.task_agent import TaskAgent
from taskflow.config import create_client


async def main() -> None:
    client = create_client()

    # Create a TaskFlow agent
    task_agent = TaskAgent(client=client, name="taskflow-a2a")

    # Create an A2A server exposing the agent
    server = create_a2a_server(
        agent=task_agent.agent,
        host="0.0.0.0",
        port=5000,
        name="TaskFlow Agent",
        description="A task management agent accessible via the A2A protocol.",
        skills=["task-creation", "task-listing", "task-management"],
    )

    print("=== A2A Server ===\n")
    print(f"Agent card:")
    card = server.agent_card
    print(f"  Name:        {card.name}")
    print(f"  Description: {card.description}")
    print(f"  Skills:      {', '.join(card.skills)}")
    print(f"  Endpoint:    {card.endpoint}")
    print(f"  Version:     {card.version}")

    # Start the server
    print()
    await server.start()
    print(f"Server running: {server.is_running}")

    # In production, the server would keep running:
    # await asyncio.Event().wait()

    # Stop for demo purposes
    await server.stop()
    print(f"Server running: {server.is_running}")

    print("\n--- A2A Server Notes ---")
    print("In production:")
    print("  - The server runs continuously, accepting A2A requests")
    print("  - Other agents discover capabilities via the agent card")
    print("  - Tasks are submitted and processed asynchronously")
    print("  - Install agent-framework-a2a for full protocol support")


if __name__ == "__main__":
    asyncio.run(main())
