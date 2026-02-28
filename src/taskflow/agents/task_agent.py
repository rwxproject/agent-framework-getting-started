"""TaskAgent — a task-management assistant built on Microsoft Agent Framework."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from agent_framework import (
    Agent,
    AgentResponse,
    AgentResponseUpdate,
    BaseChatClient,
    MiddlewareTypes,
    ResponseStream,
    ToolTypes,
)

TASK_AGENT_INSTRUCTIONS = """\
You are a task management assistant powered by TaskFlow.

Your capabilities include:
- Creating, listing, updating, and deleting tasks
- Organizing tasks by status, priority, and tags
- Providing summaries and recommendations on task management
- Helping users plan and prioritize their work

When responding:
- Be concise and actionable
- Use structured formatting (lists, headers) when presenting multiple items
- Confirm actions taken (e.g., "Task created: ...")
- Ask clarifying questions when requests are ambiguous
"""


class TaskAgent:
    """High-level wrapper around an Agent configured for task management.

    Provides convenience methods for running the agent with task-management
    instructions pre-configured.

    Args:
        client: The chat client to use for LLM communication.
        tools: Optional tools to register with the agent.
        middleware: Optional middleware to apply to the agent.
        instructions: Override default instructions. If None, uses built-in task management prompt.
        name: Agent name. Defaults to ``"task-agent"``.
    """

    def __init__(
        self,
        client: BaseChatClient,
        *,
        tools: Sequence[ToolTypes] | None = None,
        middleware: Sequence[MiddlewareTypes] | None = None,
        instructions: str | None = None,
        name: str = "task-agent",
    ) -> None:
        self._agent = Agent(
            client=client,
            name=name,
            instructions=instructions or TASK_AGENT_INSTRUCTIONS,
            tools=list(tools) if tools else None,
            middleware=list(middleware) if middleware else None,
        )

    @property
    def agent(self) -> Agent:
        """Access the underlying Agent instance."""
        return self._agent

    async def run(self, message: str, **kwargs: Any) -> AgentResponse:
        """Send a message to the agent and get a response.

        Args:
            message: The user message to process.
            **kwargs: Additional keyword arguments forwarded to ``Agent.run()``.

        Returns:
            The agent's response.
        """
        return await self._agent.run(message, **kwargs)

    async def run_stream(
        self, message: str, **kwargs: Any
    ) -> ResponseStream[AgentResponseUpdate, AgentResponse]:
        """Send a message and get a streaming response.

        Args:
            message: The user message to process.
            **kwargs: Additional keyword arguments forwarded to ``Agent.run()``.

        Returns:
            An async iterable of response updates.
        """
        return await self._agent.run(message, stream=True, **kwargs)
