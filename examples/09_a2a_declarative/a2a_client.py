"""A2A Client — connect to an A2A server and send tasks.

Demonstrates the A2AClient connecting to a remote A2A-enabled agent,
retrieving its capabilities, and sending tasks.

Usage:
    uv run python examples/09_a2a_declarative/a2a_client.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.a2a.client import A2AClient


async def main() -> None:
    client = A2AClient()

    print("=== A2A Client ===\n")

    # Connect to an A2A server
    print("Connecting to A2A endpoint...")
    await client.connect("http://localhost:5000")
    print(f"  Connected: {client.is_connected}")
    print(f"  Endpoint: {client.endpoint}")

    # Retrieve agent card
    print("\nRetrieving agent card...")
    card = await client.get_agent_card()
    print(f"  Name:        {card.name}")
    print(f"  Description: {card.description}")
    print(f"  Endpoint:    {card.endpoint}")

    # Send tasks to the remote agent
    print("\nSending tasks...")
    tasks = [
        "Create a new task: Set up CI/CD pipeline",
        "List all high-priority tasks",
        "Update task #3 to in-progress status",
    ]

    for task_msg in tasks:
        response = await client.send_task(task_msg)
        print(f"\n  Task ID: {response.task_id}")
        print(f"  Status:  {response.status}")
        print(f"  Result:  {response.result}")

    # Disconnect
    await client.disconnect()
    print(f"\nDisconnected: {not client.is_connected}")

    print("\n--- A2A Client Notes ---")
    print("The A2A protocol enables:")
    print("  - Agent discovery via agent cards")
    print("  - Cross-process agent communication")
    print("  - Language-agnostic interoperability")
    print("  - Streaming task responses")


if __name__ == "__main__":
    asyncio.run(main())
