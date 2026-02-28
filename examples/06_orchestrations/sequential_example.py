"""Phase 6 — Sequential pipeline orchestration.

Runs a Planner -> Researcher -> Reviewer pipeline where each agent's
output feeds into the next.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.orchestrations import create_sequential_pipeline

load_dotenv()


async def main() -> None:
    """Run a sequential pipeline and show each agent's contribution."""
    client = create_client()
    orchestration = create_sequential_pipeline(client)

    print("=== Sequential Pipeline: Plan -> Research -> Review ===\n")
    result = await orchestration.run(
        "We need to build a notification service that sends email and "
        "push notifications. The team has 3 engineers and a 4-week deadline."
    )

    print("--- Final Output ---")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
