"""MCP Skills ChatMiddleware — injects remote skill content as system messages."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable

from agent_framework import ChatContext, ChatMiddleware, Content, Message

logger = logging.getLogger("taskflow.middleware")


class MCPSkillsChatMiddleware(ChatMiddleware):
    """Injects MCP-discovered skill content as system messages before the LLM call.

    Takes pre-loaded skill content (from ``MCPSkillsClient.discover()``) and
    injects it into the message list as system messages, following the same
    injection pattern as ``StaticContentMiddleware``.

    Args:
        skills_content: Mapping of skill name to markdown content.
        label: Optional prefix for debugging (default ``"[MCP-SKILL]"``).

    Usage::

        client = MCPSkillsClient("http://localhost:8000/mcp")
        result = await client.discover()

        middleware = MCPSkillsChatMiddleware(result.skills)
        agent = llm_client.as_agent(
            name="task-agent",
            tools=result.tools,
            middleware=[middleware],
        )
    """

    def __init__(
        self,
        skills_content: dict[str, str],
        label: str = "[MCP-SKILL]",
    ) -> None:
        self._skills_content = skills_content
        self._label = label

    async def process(
        self,
        context: ChatContext,
        call_next: Callable[[], Awaitable[None]],
    ) -> None:
        """Inject skill content as system messages, then proceed."""
        if self._skills_content:
            # Find insertion point: after the first system message
            insert_idx = 0
            for i, msg in enumerate(context.messages):
                if msg.role == "system":
                    insert_idx = i + 1
                    break

            # Insert each skill as a system message (reverse for order preservation)
            for skill_name in reversed(sorted(self._skills_content)):
                text = self._skills_content[skill_name]
                if self._label:
                    text = f"{self._label} [{skill_name}]\n{text}"
                sys_msg = Message(
                    role="system",
                    contents=[Content.from_text(text=text)],
                )
                context.messages.insert(insert_idx, sys_msg)

        await call_next()
