"""Phase 6 — Concurrent analysis orchestration.

Runs multiple research agents in parallel, each analysing a different
aspect of the same problem.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.orchestrations import create_concurrent_analysis

load_dotenv()


async def main() -> None:
    """Run concurrent analysis and show parallel results."""
    client = create_client()
    orchestration = create_concurrent_analysis(client)

    print("=== Concurrent Analysis: Tech + Market + Risk ===\n")
    result = await orchestration.run(
        "Evaluate the feasibility of building an AI-powered code review "
        "tool for enterprise teams."
    )

    print("--- Combined Results ---")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
