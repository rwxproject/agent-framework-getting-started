"""Context provider for long-term project memory.

Stores key decisions, facts, and notes so the agent can recall project
context across sessions.
"""

from __future__ import annotations

import re
from typing import Any

from agent_framework import BaseContextProvider, SessionContext


# Phrases that hint at a notable decision or fact
_DECISION_MARKERS = [
    re.compile(r"(?:we\s+)?decided\s+(?:to\s+)?(.+)", re.IGNORECASE),
    re.compile(r"(?:the\s+)?decision\s+is\s+(.+)", re.IGNORECASE),
    re.compile(r"(?:going|let'?s\s+go)\s+with\s+(.+)", re.IGNORECASE),
    re.compile(r"note(?:\s+that)?:\s*(.+)", re.IGNORECASE),
    re.compile(r"important:\s*(.+)", re.IGNORECASE),
    re.compile(r"remember(?:\s+that)?:\s*(.+)", re.IGNORECASE),
]

MAX_MEMORY_ENTRIES = 50


class ProjectMemoryProvider(BaseContextProvider):
    """Long-term project memory injected as context.

    State structure::

        {
            "notes": ["We decided to use PostgreSQL", ...],
            "decisions": ["Use REST over GraphQL", ...],
        }
    """

    def __init__(self) -> None:
        super().__init__(source_id="project_memory")

    async def before_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """Inject project notes and decisions."""
        notes: list[str] = state.get("notes", [])
        decisions: list[str] = state.get("decisions", [])

        if not notes and not decisions:
            return

        parts = ["## Project Memory"]
        if decisions:
            parts.append("### Key Decisions")
            parts.extend(f"- {d}" for d in decisions)
        if notes:
            parts.append("### Notes")
            parts.extend(f"- {n}" for n in notes)

        context.extend_instructions(self.source_id, "\n".join(parts))

    async def after_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """Extract decisions and notes from the conversation."""
        notes: list[str] = state.get("notes", [])
        decisions: list[str] = state.get("decisions", [])

        last_text = _extract_last_assistant_text(context)
        if not last_text:
            return

        for pattern in _DECISION_MARKERS:
            match = pattern.search(last_text)
            if match:
                entry = match.group(0).strip().rstrip(".")
                if entry not in decisions and entry not in notes:
                    if "decide" in pattern.pattern.lower() or "decision" in pattern.pattern.lower():
                        decisions.append(entry)
                    else:
                        notes.append(entry)

        # Cap growth
        state["notes"] = notes[-MAX_MEMORY_ENTRIES:]
        state["decisions"] = decisions[-MAX_MEMORY_ENTRIES:]


def _extract_last_assistant_text(context: SessionContext) -> str | None:
    """Pull the last assistant message text from the session context."""
    try:
        messages = context.messages if hasattr(context, "messages") else []
        for msg in reversed(messages):
            if getattr(msg, "role", None) == "assistant":
                content = getattr(msg, "content", None)
                if isinstance(content, str):
                    return content
                if isinstance(content, list):
                    return " ".join(
                        getattr(c, "text", str(c)) for c in content
                    )
        return None
    except Exception:
        return None
