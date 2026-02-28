"""Timing middleware that measures agent execution duration."""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable

from agent_framework import AgentContext, AgentMiddleware

logger = logging.getLogger("taskflow.middleware")


class TimingMiddleware(AgentMiddleware):
    """Measures and reports the wall-clock duration of agent runs.

    After each run, timing data is stored in ``context.metadata["timing"]``
    and also kept on the middleware instance via ``last_duration_ms``.
    """

    def __init__(self) -> None:
        self.last_duration_ms: float = 0.0

    async def process(
        self,
        context: AgentContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Measure execution time around the agent call."""
        start = time.perf_counter()

        await call_next()

        elapsed_ms = (time.perf_counter() - start) * 1000
        self.last_duration_ms = elapsed_ms
        context.metadata["timing"] = {"duration_ms": elapsed_ms}  # type: ignore[index]

        agent_name = context.agent.name or "unnamed"
        logger.info("Agent '%s' execution time: %.1fms", agent_name, elapsed_ms)
