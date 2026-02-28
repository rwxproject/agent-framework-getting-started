"""Tests for Phase 2 — task tools (direct invocation, no agent needed)."""

from __future__ import annotations

import pytest

from taskflow.tools.task_tools import (
    create_task,
    delete_task,
    get_task_store,
    list_tasks,
    reset_task_store,
    update_task,
)


@pytest.fixture(autouse=True)
def _clean_store() -> None:
    """Reset the in-memory task store before each test."""
    reset_task_store()


class TestCreateTask:
    @pytest.mark.asyncio
    async def test_create_returns_confirmation(self) -> None:
        result = await create_task.invoke(
            arguments={"title": "Write docs", "description": "Write Phase 2 docs", "priority": "high"}
        )
        assert "Task created" in result
        assert "Write docs" in result
        assert "high" in result

    @pytest.mark.asyncio
    async def test_create_adds_to_store(self) -> None:
        await create_task.invoke(arguments={"title": "Test task"})
        store = get_task_store()
        assert len(store) == 1
        task = next(iter(store.values()))
        assert task.title == "Test task"
        assert task.priority.value == "medium"  # default

    @pytest.mark.asyncio
    async def test_create_multiple_tasks(self) -> None:
        await create_task.invoke(arguments={"title": "Task 1"})
        await create_task.invoke(arguments={"title": "Task 2"})
        assert len(get_task_store()) == 2


class TestListTasks:
    @pytest.mark.asyncio
    async def test_list_empty_store(self) -> None:
        result = await list_tasks.invoke(arguments={})
        assert result == "No tasks found."

    @pytest.mark.asyncio
    async def test_list_shows_tasks(self) -> None:
        await create_task.invoke(arguments={"title": "Alpha"})
        await create_task.invoke(arguments={"title": "Beta"})
        result = await list_tasks.invoke(arguments={})
        assert "Alpha" in result
        assert "Beta" in result

    @pytest.mark.asyncio
    async def test_list_filter_by_status(self) -> None:
        await create_task.invoke(arguments={"title": "Todo task"})
        # All tasks default to 'todo' status
        result = await list_tasks.invoke(arguments={"status": "todo"})
        assert "Todo task" in result

        result = await list_tasks.invoke(arguments={"status": "done"})
        assert "No tasks with status" in result


class TestUpdateTask:
    @pytest.mark.asyncio
    async def test_update_title(self) -> None:
        await create_task.invoke(arguments={"title": "Original"})
        task_id = next(iter(get_task_store()))

        result = await update_task.invoke(arguments={"task_id": task_id, "title": "Updated"})
        assert "updated successfully" in result
        assert get_task_store()[task_id].title == "Updated"

    @pytest.mark.asyncio
    async def test_update_status(self) -> None:
        await create_task.invoke(arguments={"title": "My task"})
        task_id = next(iter(get_task_store()))

        await update_task.invoke(arguments={"task_id": task_id, "status": "done"})
        assert get_task_store()[task_id].status.value == "done"

    @pytest.mark.asyncio
    async def test_update_nonexistent_task(self) -> None:
        result = await update_task.invoke(arguments={"task_id": "no-such-id"})
        assert "not found" in result


class TestDeleteTask:
    @pytest.mark.asyncio
    async def test_delete_removes_task(self) -> None:
        await create_task.invoke(arguments={"title": "To delete"})
        task_id = next(iter(get_task_store()))

        result = await delete_task.invoke(arguments={"task_id": task_id})
        assert "deleted" in result
        assert len(get_task_store()) == 0

    @pytest.mark.asyncio
    async def test_delete_nonexistent_task(self) -> None:
        result = await delete_task.invoke(arguments={"task_id": "no-such-id"})
        assert "not found" in result
