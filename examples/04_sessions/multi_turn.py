"""Phase 4 — Multi-turn conversations with sessions.

Demonstrates how ``AgentSession`` maintains context across turns so the
agent can reference earlier parts of the conversation.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from agent_framework import Agent

from taskflow.config import create_client

load_dotenv()

INSTRUCTIONS = """\
You are a helpful task-management assistant. You help users plan
their work and track progress. Be concise and actionable.
"""


async def main() -> None:
    """Run a multi-turn conversation that shows session memory."""
    client = create_client()

    agent = Agent(
        client=client,
        name="task-assistant",
        instructions=INSTRUCTIONS,
    )

    # Create a session — this stores conversation history automatically
    session = agent.create_session()

    # Turn 1
    print("--- Turn 1 ---")
    result = await agent.run(
        "I need to build a REST API for our inventory system. "
        "What are the key tasks I should plan?",
        session=session,
    )
    print(result)

    # Turn 2 — the agent remembers turn 1
    print("\n--- Turn 2 ---")
    result = await agent.run(
        "Good list. Can you prioritize those tasks? "
        "The deadline is in two weeks.",
        session=session,
    )
    print(result)

    # Turn 3 — agent still has full history
    print("\n--- Turn 3 ---")
    result = await agent.run(
        "Let's start with the first task. What should I do today?",
        session=session,
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
