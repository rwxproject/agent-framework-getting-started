"""Tests for Phase 3 — middleware."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from unittest.mock import AsyncMock, MagicMock

import pytest

from agent_framework import (
    AgentContext,
    AgentResponse,
    Content,
    FunctionInvocationContext,
    Message,
)


def _make_agent_context(*, stream: bool = False) -> AgentContext:
    """Build a minimal AgentContext for testing."""
    mock_agent = MagicMock()
    mock_agent.name = "test-agent"
    msg = Message(role="user", contents=[Content.from_text(text="hello")])
    return AgentContext(agent=mock_agent, messages=[msg], stream=stream, metadata={})


def _make_function_context() -> FunctionInvocationContext:
    """Build a minimal FunctionInvocationContext for testing."""
    mock_function = MagicMock()
    mock_function.name = "test_tool"
    return FunctionInvocationContext(
        function=mock_function,
        arguments={"arg1": "value1"},
        metadata={},
    )


class TestLoggingAgentMiddleware:
    @pytest.mark.asyncio
    async def test_calls_next_and_completes(self) -> None:
        from taskflow.middleware.logging_middleware import LoggingAgentMiddleware

        middleware = LoggingAgentMiddleware()
        context = _make_agent_context()

        async def call_next() -> None:
            msg = Message(role="assistant", contents=[Content.from_text(text="Hello back!")])
            context.result = AgentResponse(messages=[msg])

        await middleware.process(context, call_next)
        assert context.result is not None
        assert "Hello back!" in context.result.text

    @pytest.mark.asyncio
    async def test_handles_streaming_context(self) -> None:
        from taskflow.middleware.logging_middleware import LoggingAgentMiddleware

        middleware = LoggingAgentMiddleware()
        context = _make_agent_context(stream=True)

        called = False

        async def call_next() -> None:
            nonlocal called
            called = True

        await middleware.process(context, call_next)
        assert called


class TestTimingMiddleware:
    @pytest.mark.asyncio
    async def test_records_duration(self) -> None:
        from taskflow.middleware.timing_middleware import TimingMiddleware

        middleware = TimingMiddleware()
        context = _make_agent_context()

        async def call_next() -> None:
            msg = Message(role="assistant", contents=[Content.from_text(text="Done")])
            context.result = AgentResponse(messages=[msg])

        await middleware.process(context, call_next)

        assert middleware.last_duration_ms > 0
        assert "timing" in context.metadata
        assert context.metadata["timing"]["duration_ms"] > 0


class TestErrorHandlerMiddleware:
    @pytest.mark.asyncio
    async def test_catches_exception_and_sets_fallback(self) -> None:
        from taskflow.middleware.error_handler import ErrorHandlerMiddleware

        middleware = ErrorHandlerMiddleware()
        context = _make_agent_context()

        async def call_next() -> None:
            raise RuntimeError("Something broke")

        await middleware.process(context, call_next)

        assert context.result is not None
        assert "something went wrong" in context.result.text.lower()

    @pytest.mark.asyncio
    async def test_custom_fallback_message(self) -> None:
        from taskflow.middleware.error_handler import ErrorHandlerMiddleware

        middleware = ErrorHandlerMiddleware(fallback_message="Custom error message.")
        context = _make_agent_context()

        async def call_next() -> None:
            raise ValueError("Bad input")

        await middleware.process(context, call_next)
        assert context.result.text == "Custom error message."

    @pytest.mark.asyncio
    async def test_passes_through_on_success(self) -> None:
        from taskflow.middleware.error_handler import ErrorHandlerMiddleware

        middleware = ErrorHandlerMiddleware()
        context = _make_agent_context()

        async def call_next() -> None:
            msg = Message(role="assistant", contents=[Content.from_text(text="All good")])
            context.result = AgentResponse(messages=[msg])

        await middleware.process(context, call_next)
        assert "All good" in context.result.text


class TestLoggingFunctionMiddleware:
    @pytest.mark.asyncio
    async def test_logs_function_call(self) -> None:
        from taskflow.middleware.logging_middleware import logging_function_middleware

        context = _make_function_context()

        async def call_next() -> None:
            context.result = "tool result"

        await logging_function_middleware(context, call_next)
        assert context.result == "tool result"


class TestErrorHandlerFunctionMiddleware:
    @pytest.mark.asyncio
    async def test_catches_tool_exception(self) -> None:
        from taskflow.middleware.error_handler import error_handler_function_middleware

        context = _make_function_context()

        async def call_next() -> None:
            raise RuntimeError("DB connection failed")

        await error_handler_function_middleware(context, call_next)
        assert "Error in tool" in context.result
        assert "DB connection failed" in context.result

    @pytest.mark.asyncio
    async def test_passes_through_on_success(self) -> None:
        from taskflow.middleware.error_handler import error_handler_function_middleware

        context = _make_function_context()

        async def call_next() -> None:
            context.result = "success"

        await error_handler_function_middleware(context, call_next)
        assert context.result == "success"
