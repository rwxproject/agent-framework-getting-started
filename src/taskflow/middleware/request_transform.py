"""Request transformation middleware.

Provides generic before/after transform hooks and a concrete PII
redaction filter.
"""

from __future__ import annotations

import inspect
import logging
import re
from collections.abc import Awaitable, Callable

from agent_framework import ChatContext, ChatMiddleware

logger = logging.getLogger("taskflow.middleware")

TransformFn = Callable[[ChatContext], None | Awaitable[None]]


class RequestTransformMiddleware(ChatMiddleware):
    """Composable before/after transform hooks for LLM calls.

    Args:
        before_transform: Called before the LLM call. Can modify
            ``context.messages`` or ``context.options``.
        after_transform: Called after the LLM call. Can inspect or
            modify ``context.result``.
    """

    def __init__(
        self,
        *,
        before_transform: TransformFn | None = None,
        after_transform: TransformFn | None = None,
    ) -> None:
        self._before = before_transform
        self._after = after_transform

    async def process(
        self,
        context: ChatContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Apply transforms around the LLM call."""
        if self._before:
            result = self._before(context)
            if inspect.isawaitable(result):
                await result

        await call_next()

        if self._after:
            result = self._after(context)
            if inspect.isawaitable(result):
                await result


class SensitiveDataFilter(ChatMiddleware):
    """Scans user messages and redacts sensitive data via regex patterns.

    Only processes messages with ``role="user"``; system and assistant
    messages are left untouched.

    Args:
        patterns: Mapping of ``{name: regex_pattern}``.  Defaults to
            common PII patterns (email, phone, SSN).
        replacement: The string to substitute for matched data.
    """

    DEFAULT_PATTERNS: dict[str, str] = {
        "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    }

    def __init__(
        self,
        patterns: dict[str, str] | None = None,
        replacement: str = "[REDACTED]",
    ) -> None:
        raw = patterns if patterns is not None else self.DEFAULT_PATTERNS
        self._patterns = {name: re.compile(pat) for name, pat in raw.items()}
        self._replacement = replacement
        self._redaction_count = 0

    @property
    def redaction_count(self) -> int:
        """Total number of redactions performed across all calls."""
        return self._redaction_count

    async def process(
        self,
        context: ChatContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Redact sensitive data in user messages, then proceed."""
        for msg in context.messages:
            if msg.role != "user":
                continue
            for content in msg.contents:
                if not hasattr(content, "text") or not content.text:
                    continue
                original = content.text
                for name, pattern in self._patterns.items():
                    content.text, count = pattern.subn(
                        self._replacement, content.text
                    )
                    if count:
                        self._redaction_count += count
                        logger.info(
                            "SensitiveDataFilter: redacted %d '%s' match(es)",
                            count,
                            name,
                        )
                if content.text != original:
                    logger.debug(
                        "SensitiveDataFilter: transformed message content"
                    )

        await call_next()
