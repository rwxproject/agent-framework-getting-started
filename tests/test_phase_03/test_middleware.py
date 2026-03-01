"""Tests for Phase 3 — middleware."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest
from agent_framework import (
    AgentContext,
    AgentResponse,
    ChatContext,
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


# ---------------------------------------------------------------------------
# ChatContext helper
# ---------------------------------------------------------------------------


def _make_chat_context(
    *,
    user_text: str = "hello",
    system_text: str | None = "You are helpful.",
) -> ChatContext:
    """Build a minimal ChatContext for testing ChatMiddleware."""
    mock_client = MagicMock()
    messages: list[Message] = []
    if system_text:
        messages.append(Message(role="system", contents=[Content.from_text(text=system_text)]))
    messages.append(Message(role="user", contents=[Content.from_text(text=user_text)]))
    return ChatContext(client=mock_client, messages=messages, options=None)


# ---------------------------------------------------------------------------
# StaticContentMiddleware tests
# ---------------------------------------------------------------------------


class TestStaticContentMiddleware:
    @pytest.mark.asyncio
    async def test_injects_file_content(self, tmp_path: Path) -> None:
        from taskflow.middleware.content_injection import StaticContentMiddleware

        policy = tmp_path / "policy.md"
        policy.write_text("Always be polite.")

        mw = StaticContentMiddleware(policy)
        ctx = _make_chat_context()
        called = False

        async def call_next() -> None:
            nonlocal called
            called = True

        await mw.process(ctx, call_next)

        assert called
        # System msg at 0 is original instructions, injected at 1
        assert len(ctx.messages) == 3
        assert "Always be polite." in ctx.messages[1].text

    @pytest.mark.asyncio
    async def test_missing_file_skipped(self, tmp_path: Path) -> None:
        from taskflow.middleware.content_injection import StaticContentMiddleware

        mw = StaticContentMiddleware(tmp_path / "nonexistent.md")
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        # No extra messages injected
        assert len(ctx.messages) == 2

    @pytest.mark.asyncio
    async def test_label_prefix(self, tmp_path: Path) -> None:
        from taskflow.middleware.content_injection import StaticContentMiddleware

        f = tmp_path / "data.md"
        f.write_text("Some content")

        mw = StaticContentMiddleware(f, label="[POLICY]")
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        injected = ctx.messages[1].text
        assert injected.startswith("[POLICY]")
        assert "Some content" in injected

    @pytest.mark.asyncio
    async def test_multiple_files_preserve_order(self, tmp_path: Path) -> None:
        from taskflow.middleware.content_injection import StaticContentMiddleware

        f1 = tmp_path / "first.md"
        f1.write_text("First file")
        f2 = tmp_path / "second.md"
        f2.write_text("Second file")

        mw = StaticContentMiddleware(f1, f2)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        # system(0), first(1), second(2), user(3)
        assert len(ctx.messages) == 4
        assert "First file" in ctx.messages[1].text
        assert "Second file" in ctx.messages[2].text

    @pytest.mark.asyncio
    async def test_no_cache_rereads(self, tmp_path: Path) -> None:
        from taskflow.middleware.content_injection import StaticContentMiddleware

        f = tmp_path / "live.md"
        f.write_text("Version 1")

        mw = StaticContentMiddleware(f, cache=False)

        # First call
        ctx1 = _make_chat_context()

        async def noop() -> None:
            pass

        await mw.process(ctx1, noop)
        assert "Version 1" in ctx1.messages[1].text

        # Update file
        f.write_text("Version 2")

        ctx2 = _make_chat_context()
        await mw.process(ctx2, noop)
        assert "Version 2" in ctx2.messages[1].text


# ---------------------------------------------------------------------------
# DynamicContextMiddleware tests
# ---------------------------------------------------------------------------


class TestDynamicContextMiddleware:
    @pytest.mark.asyncio
    async def test_sync_provider(self) -> None:
        from taskflow.middleware.dynamic_context import DynamicContextMiddleware

        def provider(_ctx: ChatContext) -> str:
            return "Dynamic info"

        mw = DynamicContextMiddleware(provider)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert len(ctx.messages) == 3
        assert "Dynamic info" in ctx.messages[1].text

    @pytest.mark.asyncio
    async def test_async_provider(self) -> None:
        from taskflow.middleware.dynamic_context import DynamicContextMiddleware

        async def provider(_ctx: ChatContext) -> str:
            return "Async dynamic info"

        mw = DynamicContextMiddleware(provider)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert len(ctx.messages) == 3
        assert "Async dynamic info" in ctx.messages[1].text

    @pytest.mark.asyncio
    async def test_empty_content_skipped(self) -> None:
        from taskflow.middleware.dynamic_context import DynamicContextMiddleware

        def provider(_ctx: ChatContext) -> str:
            return ""

        mw = DynamicContextMiddleware(provider)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        # No extra message injected
        assert len(ctx.messages) == 2

    @pytest.mark.asyncio
    async def test_label_applied(self) -> None:
        from taskflow.middleware.dynamic_context import DynamicContextMiddleware

        def provider(_ctx: ChatContext) -> str:
            return "info"

        mw = DynamicContextMiddleware(provider, label="[CTX]")
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert ctx.messages[1].text.startswith("[CTX]")


class TestTimestampContext:
    @pytest.mark.asyncio
    async def test_injects_timestamp(self) -> None:
        from taskflow.middleware.dynamic_context import timestamp_context

        mw = timestamp_context()
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        injected = ctx.messages[1].text
        assert "Current date and time:" in injected
        assert "UTC" in injected


class TestUserContext:
    @pytest.mark.asyncio
    async def test_injects_user_info(self) -> None:
        from taskflow.middleware.dynamic_context import user_context

        mw = user_context("alice", role="admin", extra={"team": "Platform"})
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        injected = ctx.messages[1].text
        assert "alice" in injected
        assert "admin" in injected
        assert "Platform" in injected


# ---------------------------------------------------------------------------
# SensitiveDataFilter tests
# ---------------------------------------------------------------------------


class TestSensitiveDataFilter:
    @pytest.mark.asyncio
    async def test_redacts_email(self) -> None:
        from taskflow.middleware.request_transform import SensitiveDataFilter

        mw = SensitiveDataFilter()
        ctx = _make_chat_context(user_text="Contact me at alice@example.com please")

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        user_msg = [m for m in ctx.messages if m.role == "user"][0]
        assert "alice@example.com" not in user_msg.text
        assert "[REDACTED]" in user_msg.text
        assert mw.redaction_count == 1

    @pytest.mark.asyncio
    async def test_skips_non_user_messages(self) -> None:
        from taskflow.middleware.request_transform import SensitiveDataFilter

        mw = SensitiveDataFilter()
        ctx = _make_chat_context(system_text="System email: sys@test.com")

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        sys_msg = ctx.messages[0]
        assert "sys@test.com" in sys_msg.text
        assert mw.redaction_count == 0

    @pytest.mark.asyncio
    async def test_counts_multiple_redactions(self) -> None:
        from taskflow.middleware.request_transform import SensitiveDataFilter

        mw = SensitiveDataFilter()
        ctx = _make_chat_context(
            user_text="Email: a@b.com, phone: 555-123-4567, SSN: 123-45-6789"
        )

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert mw.redaction_count == 3
        user_msg = [m for m in ctx.messages if m.role == "user"][0]
        assert "a@b.com" not in user_msg.text
        assert "555-123-4567" not in user_msg.text
        assert "123-45-6789" not in user_msg.text

    @pytest.mark.asyncio
    async def test_custom_patterns(self) -> None:
        from taskflow.middleware.request_transform import SensitiveDataFilter

        mw = SensitiveDataFilter(
            patterns={"credit_card": r"\b\d{4}-\d{4}-\d{4}-\d{4}\b"},
            replacement="[CC-REDACTED]",
        )
        ctx = _make_chat_context(user_text="Card: 1234-5678-9012-3456")

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        user_msg = [m for m in ctx.messages if m.role == "user"][0]
        assert "1234-5678-9012-3456" not in user_msg.text
        assert "[CC-REDACTED]" in user_msg.text


# ---------------------------------------------------------------------------
# RequestTransformMiddleware tests
# ---------------------------------------------------------------------------


class TestRequestTransformMiddleware:
    @pytest.mark.asyncio
    async def test_before_transform_called(self) -> None:
        from taskflow.middleware.request_transform import RequestTransformMiddleware

        transformed = []

        def before(ctx: ChatContext) -> None:
            transformed.append("before")

        mw = RequestTransformMiddleware(before_transform=before)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert transformed == ["before"]

    @pytest.mark.asyncio
    async def test_after_transform_called(self) -> None:
        from taskflow.middleware.request_transform import RequestTransformMiddleware

        transformed = []

        def after(ctx: ChatContext) -> None:
            transformed.append("after")

        mw = RequestTransformMiddleware(after_transform=after)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        assert transformed == ["after"]

    @pytest.mark.asyncio
    async def test_async_transforms(self) -> None:
        from taskflow.middleware.request_transform import RequestTransformMiddleware

        order: list[str] = []

        async def before(ctx: ChatContext) -> None:
            order.append("before")

        async def after(ctx: ChatContext) -> None:
            order.append("after")

        mw = RequestTransformMiddleware(before_transform=before, after_transform=after)
        ctx = _make_chat_context()

        async def call_next() -> None:
            order.append("call")

        await mw.process(ctx, call_next)

        assert order == ["before", "call", "after"]
