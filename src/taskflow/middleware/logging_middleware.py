"""Logging middleware for agent and function invocations."""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable

from agent_framework import (
    AgentContext,
    AgentMiddleware,
    FunctionInvocationContext,
    function_middleware,
)

logger = logging.getLogger("taskflow.middleware")


class LoggingAgentMiddleware(AgentMiddleware):
    """Logs before and after each agent invocation.

    Logs the agent name, number of messages, and whether the call
    is streaming. After execution, logs the result length.
    """

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Process the agent invocation with logging."""
        agent_name = context.agent.name or "unnamed"
        msg_count = len(context.messages)
        logger.info(
            "Agent '%s' invoked with %d message(s), stream=%s",
            agent_name,
            msg_count,
            context.stream,
        )

        await call_next()

        if context.result and hasattr(context.result, "text"):
            result_len = len(context.result.text)
            logger.info("Agent '%s' completed — response length: %d chars", agent_name, result_len)
        else:
            logger.info("Agent '%s' completed (streaming or no text result)", agent_name)


@function_middleware
async def logging_function_middleware(
    context: FunctionInvocationContext,
    call_next: Callable[[], Awaitable[None]],
) -> None:
    """Log function/tool invocations with timing information."""
    func_name = context.function.name
    logger.info("Tool '%s' called with arguments: %s", func_name, context.arguments)

    start = time.perf_counter()
    await call_next()
    elapsed_ms = (time.perf_counter() - start) * 1000

    logger.info("Tool '%s' completed in %.1fms — result: %s", func_name, elapsed_ms, context.result)
