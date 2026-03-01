"""Dynamic context injection middleware.

Accepts a callable that produces content at runtime and injects it as a
system message before the LLM call.
"""

from __future__ import annotations

import inspect
import logging
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone

from agent_framework import ChatContext, ChatMiddleware, Content, Message

logger = logging.getLogger("taskflow.middleware")

ContentProviderFn = Callable[[ChatContext], str | Awaitable[str]]


class DynamicContextMiddleware(ChatMiddleware):
    """Injects dynamically computed content as a system message before the LLM call.

    The ``provider`` callable receives the :class:`ChatContext` and returns a
    string (or an awaitable string).  If the provider returns an empty string,
    no message is injected.

    Args:
        provider: A sync or async callable ``(ChatContext) -> str``.
        label: Optional prefix for debugging (e.g., ``"[USER]"``).
    """

    def __init__(
        self,
        provider: ContentProviderFn,
        *,
        label: str | None = None,
    ) -> None:
        self._provider = provider
        self._label = label

    async def process(
        self,
        context: ChatContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Compute and inject dynamic content, then proceed."""
        result = self._provider(context)
        if inspect.isawaitable(result):
            result = await result

        text: str = result  # type: ignore[assignment]
        if text:
            if self._label:
                text = f"{self._label}\n{text}"

            # Insert after the first system message
            insert_idx = 0
            for i, msg in enumerate(context.messages):
                if msg.role == "system":
                    insert_idx = i + 1
                    break

            sys_msg = Message(
                role="system",
                contents=[Content.from_text(text=text)],
            )
            context.messages.insert(insert_idx, sys_msg)

        await call_next()


# ---------------------------------------------------------------------------
# Convenience factories
# ---------------------------------------------------------------------------


def timestamp_context() -> DynamicContextMiddleware:
    """Create middleware that injects the current UTC timestamp."""

    def _provide(_ctx: ChatContext) -> str:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        return f"Current date and time: {now}"

    return DynamicContextMiddleware(_provide, label="[TIMESTAMP]")


def user_context(
    username: str,
    role: str = "user",
    extra: dict[str, str] | None = None,
) -> DynamicContextMiddleware:
    """Create middleware that injects user information.

    Args:
        username: The current user's name.
        role: The user's role (e.g., ``"admin"``, ``"developer"``).
        extra: Additional key-value pairs to include.
    """

    def _provide(_ctx: ChatContext) -> str:
        lines = [f"Current user: {username}", f"Role: {role}"]
        if extra:
            for key, value in extra.items():
                lines.append(f"{key}: {value}")
        return "\n".join(lines)

    return DynamicContextMiddleware(_provide, label="[USER]")
