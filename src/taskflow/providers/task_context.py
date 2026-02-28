"""Context provider that makes the current task list available to the agent.

Injects a summary of existing tasks so the agent can reference, update,
or reason about the user's work items without a separate tool call.
"""

from __future__ import annotations

from typing import Any

from agent_framework import BaseContextProvider, SessionContext

from taskflow.models import Task


class TaskContextProvider(BaseContextProvider):
    """Provides current task list as dynamic context.

    State structure::

        {
            "tasks": [<Task dict>, ...]
        }

    Populate ``state["tasks"]`` before the first run (e.g., from a database)
    or let the agent accumulate tasks via tool calls.
    """

    def __init__(self) -> None:
        super().__init__(source_id="task_context")

    async def before_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """Inject the task list as contextual instructions."""
        raw_tasks: list[dict[str, Any]] = state.get("tasks", [])
        if not raw_tasks:
            context.extend_instructions(
                self.source_id,
                "## Current Tasks\nNo tasks exist yet.",
            )
            return

        lines = ["## Current Tasks"]
        for t in raw_tasks:
            task = Task(**t) if isinstance(t, dict) else t
            status = task.status.value if hasattr(task.status, "value") else task.status
            priority = task.priority.value if hasattr(task.priority, "value") else task.priority
            lines.append(
                f"- [{status.upper()}] ({priority}) {task.title}"
                + (f" — {task.description[:80]}" if task.description else "")
            )

        context.extend_instructions(self.source_id, "\n".join(lines))

    async def after_run(
        self,
        *,
        agent: Any,
        session: Any,
        context: SessionContext,
        state: dict[str, Any],
    ) -> None:
        """No-op — task list is updated externally via tools."""
