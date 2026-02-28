"""DevUI Testing — launch an interactive testing interface.

Demonstrates launching the Agent Framework DevUI for interactive
agent testing during development.

Usage:
    uv run python examples/10_production/devui_testing.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.agents.task_agent import TaskAgent
from taskflow.config import create_client
from taskflow.hosting.devui_server import launch_devui


async def main() -> None:
    print("=== DevUI Testing Server ===\n")

    # Create a TaskFlow agent
    client = create_client()
    task_agent = TaskAgent(client=client, name="devui-test-agent")

    # Launch DevUI
    result = launch_devui(
        agent=task_agent.agent,
        port=5001,
        host="127.0.0.1",
        open_browser=True,
    )

    print(f"\nResult: {result['status']}")

    if result["status"] == "ready":
        print(f"DevUI available at: {result['url']}")
        print("Features:")
        print("  - Interactive chat with the agent")
        print("  - Tool call inspection")
        print("  - Conversation history")
        print("  - Response debugging")
    else:
        print(f"\nNote: {result.get('reason', 'DevUI not available')}")
        print("Install DevUI:")
        print("  uv pip install 'agent-framework-getting-started[devui]'")

    print("\n--- DevUI Tips ---")
    print("  - Use DevUI during development for rapid testing")
    print("  - Inspect tool calls to debug agent behavior")
    print("  - Test edge cases with various inputs")
    print("  - Share DevUI URL with teammates for collaborative testing")


if __name__ == "__main__":
    asyncio.run(main())
