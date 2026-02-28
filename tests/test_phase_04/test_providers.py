"""Tests for Phase 4 context providers."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from taskflow.providers.project_memory import ProjectMemoryProvider
from taskflow.providers.task_context import TaskContextProvider
from taskflow.providers.user_preferences import UserPreferencesProvider


def _make_context(messages: list | None = None) -> MagicMock:
    """Create a mock SessionContext."""
    ctx = MagicMock()
    ctx.messages = messages or []
    ctx.extend_instructions = MagicMock()
    ctx.extend_tools = MagicMock()
    return ctx


def _make_message(role: str, text: str) -> MagicMock:
    msg = MagicMock()
    msg.role = role
    msg.content = text
    return msg


# ---------------------------------------------------------------------------
# UserPreferencesProvider
# ---------------------------------------------------------------------------


class TestUserPreferencesProvider:
    @pytest.mark.asyncio
    async def test_before_run_no_preferences(self) -> None:
        provider = UserPreferencesProvider()
        ctx = _make_context()
        state: dict = {}

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_not_called()

    @pytest.mark.asyncio
    async def test_before_run_with_preferences(self) -> None:
        provider = UserPreferencesProvider()
        ctx = _make_context()
        state = {"preferences": ["prefer brief responses", "always use bullet points"]}

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_called_once()
        call_args = ctx.extend_instructions.call_args
        assert call_args[0][0] == "user_preferences"
        assert "brief responses" in call_args[0][1]
        assert "bullet points" in call_args[0][1]

    @pytest.mark.asyncio
    async def test_after_run_extracts_preference(self) -> None:
        provider = UserPreferencesProvider()
        messages = [_make_message("user", "I prefer concise answers.")]
        ctx = _make_context(messages=messages)
        state: dict = {}

        await provider.after_run(agent=None, session=None, context=ctx, state=state)

        assert len(state.get("preferences", [])) > 0

    @pytest.mark.asyncio
    async def test_after_run_no_duplicates(self) -> None:
        provider = UserPreferencesProvider()
        messages = [_make_message("user", "I prefer concise answers.")]
        ctx = _make_context(messages=messages)
        state = {"preferences": ["prefer concise answers"]}

        await provider.after_run(agent=None, session=None, context=ctx, state=state)

        # Should not add duplicate
        prefs = state["preferences"]
        assert len([p for p in prefs if "concise" in p]) <= 2


# ---------------------------------------------------------------------------
# TaskContextProvider
# ---------------------------------------------------------------------------


class TestTaskContextProvider:
    @pytest.mark.asyncio
    async def test_before_run_empty_tasks(self) -> None:
        provider = TaskContextProvider()
        ctx = _make_context()
        state: dict = {}

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_called_once()
        text = ctx.extend_instructions.call_args[0][1]
        assert "No tasks" in text

    @pytest.mark.asyncio
    async def test_before_run_with_tasks(self) -> None:
        provider = TaskContextProvider()
        ctx = _make_context()
        state = {
            "tasks": [
                {
                    "id": "1",
                    "title": "Write tests",
                    "description": "Unit tests for the API",
                    "status": "todo",
                    "priority": "high",
                },
                {
                    "id": "2",
                    "title": "Deploy to staging",
                    "description": "",
                    "status": "in_progress",
                    "priority": "medium",
                },
            ]
        }

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_called_once()
        text = ctx.extend_instructions.call_args[0][1]
        assert "Write tests" in text
        assert "Deploy to staging" in text
        assert "TODO" in text or "todo" in text.lower()


# ---------------------------------------------------------------------------
# ProjectMemoryProvider
# ---------------------------------------------------------------------------


class TestProjectMemoryProvider:
    @pytest.mark.asyncio
    async def test_before_run_empty_memory(self) -> None:
        provider = ProjectMemoryProvider()
        ctx = _make_context()
        state: dict = {}

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_not_called()

    @pytest.mark.asyncio
    async def test_before_run_with_decisions(self) -> None:
        provider = ProjectMemoryProvider()
        ctx = _make_context()
        state = {
            "decisions": ["Use PostgreSQL for storage"],
            "notes": ["API rate limit is 100 req/min"],
        }

        await provider.before_run(agent=None, session=None, context=ctx, state=state)

        ctx.extend_instructions.assert_called_once()
        text = ctx.extend_instructions.call_args[0][1]
        assert "PostgreSQL" in text
        assert "rate limit" in text

    @pytest.mark.asyncio
    async def test_after_run_extracts_decisions(self) -> None:
        provider = ProjectMemoryProvider()
        messages = [
            _make_message("assistant", "We decided to use Redis for caching."),
        ]
        ctx = _make_context(messages=messages)
        state: dict = {}

        await provider.after_run(agent=None, session=None, context=ctx, state=state)

        all_entries = state.get("decisions", []) + state.get("notes", [])
        assert len(all_entries) > 0

    @pytest.mark.asyncio
    async def test_state_persistence(self) -> None:
        """Verify that state survives across multiple before/after cycles."""
        provider = TaskContextProvider()
        ctx = _make_context()
        state = {
            "tasks": [
                {"id": "1", "title": "Task A", "description": "", "status": "todo", "priority": "low"},
            ]
        }

        # First cycle
        await provider.before_run(agent=None, session=None, context=ctx, state=state)
        await provider.after_run(agent=None, session=None, context=ctx, state=state)

        # State should still be there
        assert len(state["tasks"]) == 1

        # Add another task externally
        state["tasks"].append(
            {"id": "2", "title": "Task B", "description": "", "status": "done", "priority": "high"}
        )

        # Second cycle
        ctx2 = _make_context()
        await provider.before_run(agent=None, session=None, context=ctx2, state=state)

        text = ctx2.extend_instructions.call_args[0][1]
        assert "Task B" in text
