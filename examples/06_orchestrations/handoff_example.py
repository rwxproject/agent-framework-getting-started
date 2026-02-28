"""Phase 6 — Handoff orchestration.

A triage agent classifies the request and routes it to the
appropriate specialist.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.orchestrations import create_support_handoff

load_dotenv()


async def main() -> None:
    """Run handoff orchestration and show agent routing."""
    client = create_client()
    orchestration = create_support_handoff(client)

    requests = [
        "I need a plan for migrating our database from MySQL to PostgreSQL.",
        "What are the latest best practices for API rate limiting?",
        "Can you review this architecture diagram and give feedback?",
    ]

    for i, request in enumerate(requests, 1):
        print(f"=== Request {i} ===")
        print(f"User: {request}\n")
        result = await orchestration.run(request)
        print(f"Result: {result}\n")
        print("-" * 60)


if __name__ == "__main__":
    asyncio.run(main())
