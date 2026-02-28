"""Phase 4 — Context providers for dynamic instruction injection.

Shows how ``UserPreferencesProvider`` and ``TaskContextProvider`` enrich
agent behaviour based on accumulated session state.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from agent_framework import Agent

from taskflow.config import create_client
from taskflow.providers import TaskContextProvider, UserPreferencesProvider

load_dotenv()

INSTRUCTIONS = """\
You are a task-management assistant. Help users organise and track work.
Respect their stated preferences.
"""


async def main() -> None:
    """Demonstrate context providers across multiple turns."""
    client = create_client()

    prefs_provider = UserPreferencesProvider()
    task_provider = TaskContextProvider()

    agent = Agent(
        client=client,
        name="task-assistant",
        instructions=INSTRUCTIONS,
        context_providers=[prefs_provider, task_provider],
    )

    session = agent.create_session()

    # Seed the task context with some existing tasks
    session.state.setdefault("task_context", {})["tasks"] = [
        {
            "id": "1",
            "title": "Design database schema",
            "description": "Create the initial DB schema for the inventory system",
            "status": "in_progress",
            "priority": "high",
        },
        {
            "id": "2",
            "title": "Set up CI/CD pipeline",
            "description": "",
            "status": "todo",
            "priority": "medium",
        },
    ]

    # Turn 1 — agent sees tasks from context provider
    print("--- Turn 1: Agent sees existing tasks ---")
    result = await agent.run(
        "What's the current status of my project?",
        session=session,
    )
    print(result)

    # Turn 2 — user states a preference
    print("\n--- Turn 2: User states preference ---")
    result = await agent.run(
        "I prefer bullet-point responses, keep them short.",
        session=session,
    )
    print(result)

    # Turn 3 — preference should be applied
    print("\n--- Turn 3: Preference applied ---")
    result = await agent.run(
        "Give me a summary of next steps.",
        session=session,
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
