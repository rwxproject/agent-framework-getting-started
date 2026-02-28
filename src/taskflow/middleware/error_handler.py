"""Error-handling middleware for agent and function invocations."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable

from agent_framework import (
    AgentContext,
    AgentMiddleware,
    AgentResponse,
    Content,
    FunctionInvocationContext,
    Message,
    function_middleware,
)

logger = logging.getLogger("taskflow.middleware")


class ErrorHandlerMiddleware(AgentMiddleware):
    """Catches exceptions during agent execution and returns a fallback response.

    Instead of letting the exception propagate, this middleware logs the error
    and sets a user-friendly fallback message on the context result.
    """

    def __init__(self, fallback_message: str | None = None) -> None:
        self.fallback_message = (
            fallback_message
            or "I'm sorry, something went wrong while processing your request. Please try again."
        )

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Wrap the agent call in a try/except and provide a fallback."""
        try:
            await call_next()
        except Exception:
            agent_name = context.agent.name or "unnamed"
            logger.exception("Agent '%s' raised an exception", agent_name)

            fallback_msg = Message(
                role="assistant",
                contents=[Content.from_text(text=self.fallback_message)],
            )
            context.result = AgentResponse(messages=[fallback_msg])


@function_middleware
async def error_handler_function_middleware(
    context: FunctionInvocationContext,
    call_next: Callable[[], Awaitable[None]],
) -> None:
    """Catch tool errors and return a user-friendly message instead of a traceback."""
    try:
        await call_next()
    except Exception as exc:
        func_name = context.function.name
        logger.exception("Tool '%s' raised an exception", func_name)
        context.result = f"Error in tool '{func_name}': {exc}"
