"""Phase 3 Example — Content Injection Middleware.

Demonstrates three ChatMiddleware patterns for injecting and transforming
content before the LLM call:

1. StaticContentMiddleware — load markdown policies from disk.
2. DynamicContextMiddleware — inject runtime info (timestamp, user, sprint).
3. SensitiveDataFilter — redact PII from user messages.

Usage:
    uv run python examples/03_middleware/content_injection.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.middleware import (
    DynamicContextMiddleware,
    SensitiveDataFilter,
    StaticContentMiddleware,
    timestamp_context,
    user_context,
)

load_dotenv()

CONTENT_DIR = Path(__file__).parent / "content"


async def demo_static_content() -> None:
    """Demo 1: Inject policy files as system context."""
    print("=" * 60)
    print("Demo 1: StaticContentMiddleware")
    print("=" * 60)

    client = create_client()
    agent = client.as_agent(
        name="policy-agent",
        instructions="You are a task management assistant.",
        middleware=[
            StaticContentMiddleware(
                CONTENT_DIR / "task_policy.md",
                CONTENT_DIR / "response_guidelines.md",
                label="[POLICY]",
            ),
        ],
    )

    response = await agent.run("Create a new task for fixing the login page timeout bug.")
    print(f"\nResponse:\n{response}\n")


async def demo_dynamic_context() -> None:
    """Demo 2: Inject runtime-computed context."""
    print("=" * 60)
    print("Demo 2: DynamicContextMiddleware")
    print("=" * 60)

    # Custom sprint provider
    def sprint_context(_ctx) -> str:
        return (
            "Current sprint: Sprint 14 (2026-02-23 to 2026-03-08)\n"
            "Sprint goal: Complete authentication module\n"
            "Remaining capacity: 18 story points"
        )

    client = create_client()
    agent = client.as_agent(
        name="sprint-agent",
        instructions="You are a task management assistant. Use context provided to give accurate, relevant answers.",
        middleware=[
            timestamp_context(),
            user_context("alice", role="tech-lead", extra={"team": "Platform"}),
            DynamicContextMiddleware(sprint_context, label="[SPRINT]"),
        ],
    )

    response = await agent.run("What tasks should I prioritize for this sprint?")
    print(f"\nResponse:\n{response}\n")


async def demo_sensitive_data_filter() -> None:
    """Demo 3: Redact PII before it reaches the LLM."""
    print("=" * 60)
    print("Demo 3: SensitiveDataFilter")
    print("=" * 60)

    pii_filter = SensitiveDataFilter()

    client = create_client()
    agent = client.as_agent(
        name="pii-agent",
        instructions="You are a helpful assistant. Repeat back any information the user provides.",
        middleware=[pii_filter],
    )

    response = await agent.run(
        "My email is alice@example.com and my phone is 555-123-4567. "
        "Assign TASK-0042 to me."
    )
    print(f"\nResponse:\n{response}")
    print(f"\nTotal redactions: {pii_filter.redaction_count}\n")


async def main() -> None:
    await demo_static_content()
    await demo_dynamic_context()
    await demo_sensitive_data_filter()


if __name__ == "__main__":
    asyncio.run(main())
