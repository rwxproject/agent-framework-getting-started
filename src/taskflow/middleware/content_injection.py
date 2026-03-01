"""Static content injection middleware.

Reads markdown files from disk and injects them as system messages
before the LLM call using the ChatMiddleware layer.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from pathlib import Path

from agent_framework import ChatContext, ChatMiddleware, Content, Message

logger = logging.getLogger("taskflow.middleware")


class StaticContentMiddleware(ChatMiddleware):
    """Injects static content from files as system messages before the LLM call.

    Reads one or more markdown/text files and prepends their content as system
    messages after the first existing system message (preserving the agent's
    primary instructions).

    Args:
        *file_paths: Paths to files whose content should be injected.
        label: Optional prefix for debugging (e.g., ``"[POLICY]"``).
        cache: If ``True`` (default), files are read once at construction time.
            Set to ``False`` to re-read files on every LLM call (useful during
            development).
    """

    def __init__(
        self,
        *file_paths: str | Path,
        label: str | None = None,
        cache: bool = True,
    ) -> None:
        self._file_paths = [Path(p) for p in file_paths]
        self._label = label
        self._cache = cache
        self._cached_contents: list[str] | None = None

        if cache:
            self._cached_contents = self._read_files()

    def _read_files(self) -> list[str]:
        """Read all configured files, skipping any that are missing."""
        contents: list[str] = []
        for path in self._file_paths:
            try:
                text = path.read_text(encoding="utf-8").strip()
                if text:
                    contents.append(text)
            except FileNotFoundError:
                logger.warning("StaticContentMiddleware: file not found — %s", path)
            except OSError:
                logger.warning("StaticContentMiddleware: could not read — %s", path)
        return contents

    def _get_contents(self) -> list[str]:
        if self._cache and self._cached_contents is not None:
            return self._cached_contents
        return self._read_files()

    async def process(
        self,
        context: ChatContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Inject file contents as system messages, then proceed."""
        contents = self._get_contents()

        if contents:
            # Find insertion point: after the first system message
            insert_idx = 0
            for i, msg in enumerate(context.messages):
                if msg.role == "system":
                    insert_idx = i + 1
                    break

            # Insert in reverse so ordering is preserved
            for text in reversed(contents):
                if self._label:
                    text = f"{self._label}\n{text}"
                sys_msg = Message(
                    role="system",
                    contents=[Content.from_text(text=text)],
                )
                context.messages.insert(insert_idx, sys_msg)

        await call_next()
