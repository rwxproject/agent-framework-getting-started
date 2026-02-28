"""Middleware — agent-level logging and timing.

Demonstrates using LoggingAgentMiddleware and TimingMiddleware
to observe agent execution.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio
import logging

from dotenv import load_dotenv

load_dotenv()

# Enable logging so middleware output is visible
logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")


async def main() -> None:
    from taskflow.config import create_client
    from taskflow.middleware.logging_middleware import LoggingAgentMiddleware
    from taskflow.middleware.timing_middleware import TimingMiddleware

    client = create_client()
    timing = TimingMiddleware()

    agent = client.as_agent(
        name="task-agent",
        instructions="You are a helpful task management assistant. Be concise.",
        middleware=[LoggingAgentMiddleware(), timing],
    )

    print("=== Running agent with logging + timing middleware ===\n")
    response = await agent.run("What are 3 tips for better task prioritization?")
    print(f"\n{response.text}")
    print(f"\n--- Execution time: {timing.last_duration_ms:.1f}ms ---")


if __name__ == "__main__":
    asyncio.run(main())
