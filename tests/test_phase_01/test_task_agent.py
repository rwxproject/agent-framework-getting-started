"""Tests for Phase 1 — TaskAgent."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from agent_framework import AgentResponse, Content, Message


@pytest.fixture()
def mock_client() -> MagicMock:
    """Create a mock BaseChatClient that returns a fixed response."""
    client = MagicMock()
    client.as_agent = MagicMock()

    # Mock get_response to return a ChatResponse with a message
    msg = Message(role="assistant", contents=[Content.from_text(text="Hello! I can help you manage tasks.")])
    chat_response = MagicMock()
    chat_response.messages = [msg]
    chat_response.text = msg.text
    client.get_response = AsyncMock(return_value=chat_response)

    return client


class TestTaskAgentCreation:
    """Test TaskAgent can be instantiated."""

    def test_create_with_defaults(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TaskAgent

        agent = TaskAgent(mock_client)
        assert agent.agent is not None
        assert agent.agent.name == "task-agent"

    def test_create_with_custom_name(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TaskAgent

        agent = TaskAgent(mock_client, name="custom-agent")
        assert agent.agent.name == "custom-agent"

    def test_create_with_custom_instructions(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TaskAgent

        agent = TaskAgent(mock_client, instructions="Be brief.")
        assert agent.agent.default_options["instructions"] == "Be brief."

    def test_default_instructions_are_set(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TASK_AGENT_INSTRUCTIONS, TaskAgent

        agent = TaskAgent(mock_client)
        assert agent.agent.default_options["instructions"] == TASK_AGENT_INSTRUCTIONS


class TestTaskAgentRun:
    """Test TaskAgent.run() returns an AgentResponse."""

    @pytest.mark.asyncio
    async def test_run_returns_response(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TaskAgent

        agent = TaskAgent(mock_client)

        # Patch the underlying agent's run method
        expected_msg = Message(
            role="assistant",
            contents=[Content.from_text(text="Here are your tasks.")],
        )
        expected_response = AgentResponse(messages=[expected_msg])
        agent._agent.run = AsyncMock(return_value=expected_response)

        response = await agent.run("List my tasks")
        assert isinstance(response, AgentResponse)
        assert "tasks" in response.text.lower()

    @pytest.mark.asyncio
    async def test_run_stream_returns_stream(self, mock_client: MagicMock) -> None:
        from taskflow.agents.task_agent import TaskAgent

        agent = TaskAgent(mock_client)

        mock_stream = AsyncMock()
        agent._agent.run = AsyncMock(return_value=mock_stream)

        result = await agent.run_stream("List my tasks")
        agent._agent.run.assert_called_once_with("List my tasks", stream=True)
        assert result is mock_stream
