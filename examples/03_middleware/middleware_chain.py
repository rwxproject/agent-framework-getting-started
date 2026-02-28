"""Middleware — full chain with agent + function middleware.

Demonstrates combining multiple middleware layers:
  - Agent-level: LoggingAgentMiddleware, TimingMiddleware, ErrorHandlerMiddleware
  - Function-level: logging_function_middleware, error_handler_function_middleware

Shows the execution order and how middleware wraps around agent/tool calls.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio
import logging

from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(name)s | %(message)s")


async def main() -> None:
    from taskflow.config import create_client
    from taskflow.middleware.error_handler import (
        ErrorHandlerMiddleware,
        error_handler_function_middleware,
    )
    from taskflow.middleware.logging_middleware import (
        LoggingAgentMiddleware,
        logging_function_middleware,
    )
    from taskflow.middleware.timing_middleware import TimingMiddleware
    from taskflow.tools.task_tools import create_task, delete_task, list_tasks, update_task

    client = create_client()
    timing = TimingMiddleware()

    agent = client.as_agent(
        name="task-agent",
        instructions=(
            "You are a task management assistant. "
            "Use your tools to manage tasks for the user."
        ),
        tools=[create_task, list_tasks, update_task, delete_task],
        middleware=[
            # Agent-level middleware (outermost to innermost)
            ErrorHandlerMiddleware(),
            LoggingAgentMiddleware(),
            timing,
            # Function-level middleware
            logging_function_middleware,
            error_handler_function_middleware,
        ],
    )

    print("=== Full middleware chain demo ===\n")

    # This request will trigger multiple tool calls
    response = await agent.run(
        "Create two tasks: 'Deploy v2.0' with critical priority "
        "and 'Update changelog' with low priority. Then list all tasks."
    )

    print(f"\n{response.text}")
    print(f"\n--- Total execution time: {timing.last_duration_ms:.1f}ms ---")


if __name__ == "__main__":
    asyncio.run(main())
