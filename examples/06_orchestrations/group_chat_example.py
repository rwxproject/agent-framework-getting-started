"""Phase 6 — Group chat orchestration.

Three agents — planner, researcher, reviewer — collaborate in a
moderated group conversation.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.orchestrations import create_planning_group_chat

load_dotenv()


async def main() -> None:
    """Run a group chat planning session."""
    client = create_client()
    orchestration = create_planning_group_chat(client)

    print("=== Group Chat: Collaborative Planning Session ===\n")
    result = await orchestration.run(
        "Our startup needs to launch an MVP for a task management SaaS "
        "product in 6 weeks. We have a team of 4 developers. "
        "Plan the project, research key technology decisions, and "
        "review the plan for feasibility."
    )

    print("--- Final Group Chat Output ---")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
