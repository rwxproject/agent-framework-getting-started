"""Task management tools for the TaskFlow agent.

Provides CRUD operations on an in-memory task store that can be
registered with an Agent via the ``@tool`` decorator.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import Field

from agent_framework import tool

from taskflow.models import Task, TaskPriority, TaskStatus

# ---------------------------------------------------------------------------
# In-memory task store (module-level, shared across tool invocations)
# ---------------------------------------------------------------------------
_task_store: dict[str, Task] = {}


def get_task_store() -> dict[str, Task]:
    """Return the module-level task store (useful for testing)."""
    return _task_store


def reset_task_store() -> None:
    """Clear all tasks from the store (useful for testing)."""
    _task_store.clear()


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@tool
def create_task(
    title: Annotated[str, Field(description="Short title describing the task")],
    description: Annotated[str, Field(description="Detailed task description")] = "",
    priority: Annotated[str, Field(description="Priority: low, medium, high, or critical")] = "medium",
) -> str:
    """Create a new task and add it to the task list."""
    task_id = uuid.uuid4().hex[:8]
    task = Task(
        id=task_id,
        title=title,
        description=description,
        priority=TaskPriority(priority),
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    _task_store[task_id] = task
    return f"Task created: [{task_id}] {title} (priority: {priority})"


@tool
def list_tasks(
    status: Annotated[str | None, Field(description="Filter by status: todo, in_progress, done, blocked, cancelled")] = None,
) -> str:
    """List all tasks, optionally filtered by status."""
    if not _task_store:
        return "No tasks found."

    tasks = list(_task_store.values())
    if status:
        tasks = [t for t in tasks if t.status.value == status]

    if not tasks:
        return f"No tasks with status '{status}'."

    lines = []
    for t in tasks:
        lines.append(f"- [{t.id}] {t.title}  |  status: {t.status.value}  |  priority: {t.priority.value}")
    return "\n".join(lines)


@tool
def update_task(
    task_id: Annotated[str, Field(description="ID of the task to update")],
    title: Annotated[str | None, Field(description="New title")] = None,
    description: Annotated[str | None, Field(description="New description")] = None,
    status: Annotated[str | None, Field(description="New status: todo, in_progress, done, blocked, cancelled")] = None,
    priority: Annotated[str | None, Field(description="New priority: low, medium, high, critical")] = None,
) -> str:
    """Update fields on an existing task."""
    task = _task_store.get(task_id)
    if not task:
        return f"Task '{task_id}' not found."

    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if status is not None:
        task.status = TaskStatus(status)
    if priority is not None:
        task.priority = TaskPriority(priority)
    task.updated_at = datetime.now()

    return f"Task [{task_id}] updated successfully."


@tool
def delete_task(
    task_id: Annotated[str, Field(description="ID of the task to delete")],
) -> str:
    """Delete a task by its ID."""
    if task_id not in _task_store:
        return f"Task '{task_id}' not found."

    task = _task_store.pop(task_id)
    return f"Task [{task_id}] '{task.title}' deleted."
