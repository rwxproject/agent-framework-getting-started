"""Phase 6 — Magentic-One orchestration.

Uses the Magentic pattern for sophisticated, dynamic multi-agent
coordination where agent selection adapts to the conversation state.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.orchestrations import create_magentic_planner

load_dotenv()


async def main() -> None:
    """Run a Magentic orchestration for complex planning."""
    client = create_client()
    orchestration = create_magentic_planner(client)

    print("=== Magentic-One: Dynamic Multi-Agent Planning ===\n")
    result = await orchestration.run(
        "Design a comprehensive testing strategy for a microservices "
        "architecture with 12 services, including unit tests, integration "
        "tests, contract tests, and end-to-end tests. Consider CI/CD "
        "pipeline integration and test data management."
    )

    print("--- Magentic Output ---")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
