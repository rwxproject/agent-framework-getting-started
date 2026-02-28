"""Context provider that tracks and applies user preferences across sessions.

Listens for preference signals (e.g., "I prefer brief responses") and
injects them as dynamic instructions on subsequent turns.
"""

from __future__ import annotations

import re
from typing import Any

from agent_framework import BaseContextProvider, SessionContext


# Patterns that signal a user preference
_PREFERENCE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?:i\s+)?prefer\s+(.+)", re.IGNORECASE),
    re.compile(r"always\s+(.+)", re.IGNORECASE),
    re.compile(r"never\s+(.+)", re.IGNORECASE),
    re.compile(r"please\s+(?:always|don'?t)\s+(.+)", re.IGNORECASE),
    re.compile(r"i\s+like\s+(?:it\s+when\s+)?(.+)", re.IGNORECASE),
]


class UserPreferencesProvider(BaseContextProvider):
    """Remembers user preferences and injects them as instructions.

    State structure::

        {
            "preferences": ["User prefers brief responses", ...]
        }
    """

    def __init__(self) -> None:
        super().__init__(source_id="user_preferences")

    async def before_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """Inject stored preferences as dynamic instructions."""
        preferences: list[str] = state.get("preferences", [])
        if preferences:
            instructions = "## User Preferences\n" + "\n".join(
                f"- {pref}" for pref in preferences
            )
            context.extend_instructions(self.source_id, instructions)

    async def after_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """Extract new preferences from the latest user message."""
        preferences: list[str] = state.get("preferences", [])

        # Inspect the most recent user message in the session history
        last_user_text = _extract_last_user_text(context)
        if not last_user_text:
            return

        for pattern in _PREFERENCE_PATTERNS:
            match = pattern.search(last_user_text)
            if match:
                candidate = match.group(0).strip().rstrip(".")
                # Avoid duplicates
                if candidate not in preferences:
                    preferences.append(candidate)

        state["preferences"] = preferences


def _extract_last_user_text(context: SessionContext) -> str | None:
    """Pull the last user message text from the session context."""
    try:
        messages = context.messages if hasattr(context, "messages") else []
        for msg in reversed(messages):
            if getattr(msg, "role", None) == "user":
                # Message content may be str or list of Content blocks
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
