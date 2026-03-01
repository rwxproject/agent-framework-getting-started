"""Tests for Phase 5 — MCP Skills Client and Middleware."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from agent_framework import ChatContext, Content, Message

from taskflow.mcp.mcp_skills_client import MCPDiscoveryResult, MCPSkillsClient
from taskflow.middleware.mcp_skills_middleware import MCPSkillsChatMiddleware

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_chat_context(
    *,
    user_text: str = "hello",
    system_text: str | None = "You are helpful.",
) -> ChatContext:
    """Build a minimal ChatContext for testing ChatMiddleware."""
    mock_client = MagicMock()
    messages: list[Message] = []
    if system_text:
        messages.append(Message(role="system", contents=[Content.from_text(text=system_text)]))
    messages.append(Message(role="user", contents=[Content.from_text(text=user_text)]))
    return ChatContext(client=mock_client, messages=messages, options=None)


# ---------------------------------------------------------------------------
# MCPDiscoveryResult tests
# ---------------------------------------------------------------------------


class TestMCPDiscoveryResult:
    def test_defaults_empty(self) -> None:
        result = MCPDiscoveryResult()
        assert result.tools == []
        assert result.skills == {}

    def test_with_skills(self) -> None:
        result = MCPDiscoveryResult(
            skills={"task-management": "# Task Management\n..."}
        )
        assert "task-management" in result.skills

    def test_with_tools_and_skills(self) -> None:
        mock_tool = MagicMock()
        result = MCPDiscoveryResult(tools=[mock_tool], skills={"s1": "content"})
        assert len(result.tools) == 1
        assert len(result.skills) == 1


# ---------------------------------------------------------------------------
# MCPSkillsClient tests
# ---------------------------------------------------------------------------


class TestMCPSkillsClient:
    def test_init(self) -> None:
        client = MCPSkillsClient("http://localhost:8000/mcp")
        assert client.url == "http://localhost:8000/mcp"
        assert client.name == "mcp-skills"

    def test_init_custom_name(self) -> None:
        client = MCPSkillsClient("http://localhost:8000/mcp", name="custom")
        assert client.name == "custom"

    def test_get_tools(self) -> None:
        client = MCPSkillsClient("http://localhost:8000/mcp")
        tools = client.get_tools()
        assert len(tools) == 1

    @pytest.mark.asyncio
    async def test_discover_with_skills(self) -> None:
        """Test discover() with mocked fastmcp.Client."""
        mock_resource = MagicMock()
        mock_resource.uri = "skill://task-management/SKILL.md"

        mock_fastmcp_client = AsyncMock()
        mock_fastmcp_client.list_resources = AsyncMock(return_value=[mock_resource])
        mock_fastmcp_client.read_resource = AsyncMock(return_value=["# Task Management Skill"])

        # Mock the async context manager
        mock_fastmcp_client.__aenter__ = AsyncMock(return_value=mock_fastmcp_client)
        mock_fastmcp_client.__aexit__ = AsyncMock(return_value=False)

        with patch("taskflow.mcp.mcp_skills_client.MCPStreamableHTTPTool"):
            with patch(
                "fastmcp.Client",
                return_value=mock_fastmcp_client,
            ):
                client = MCPSkillsClient("http://localhost:8000/mcp")
                result = await client.discover()

                assert len(result.tools) == 1
                assert "task-management" in result.skills
                assert "Task Management" in result.skills["task-management"]

    @pytest.mark.asyncio
    async def test_discover_skips_non_skill_resources(self) -> None:
        """Test that discover() skips non-skill:// resources like bundle://."""
        mock_skill = MagicMock()
        mock_skill.uri = "skill://code-review/SKILL.md"

        mock_bundle = MagicMock()
        mock_bundle.uri = "bundle://task-management"

        mock_fastmcp_client = AsyncMock()
        mock_fastmcp_client.list_resources = AsyncMock(return_value=[mock_skill, mock_bundle])
        mock_fastmcp_client.read_resource = AsyncMock(return_value=["# Code Review"])
        mock_fastmcp_client.__aenter__ = AsyncMock(return_value=mock_fastmcp_client)
        mock_fastmcp_client.__aexit__ = AsyncMock(return_value=False)

        with patch("taskflow.mcp.mcp_skills_client.MCPStreamableHTTPTool"):
            with patch("fastmcp.Client", return_value=mock_fastmcp_client):
                client = MCPSkillsClient("http://localhost:8000/mcp")
                result = await client.discover()

                # Only skill:// resources should be in skills
                assert "code-review" in result.skills
                assert len(result.skills) == 1

    @pytest.mark.asyncio
    async def test_get_skill_content(self) -> None:
        mock_fastmcp_client = AsyncMock()
        mock_fastmcp_client.read_resource = AsyncMock(return_value=["Skill content here"])
        mock_fastmcp_client.__aenter__ = AsyncMock(return_value=mock_fastmcp_client)
        mock_fastmcp_client.__aexit__ = AsyncMock(return_value=False)

        with patch("fastmcp.Client", return_value=mock_fastmcp_client):
            client = MCPSkillsClient("http://localhost:8000/mcp")
            content = await client.get_skill_content("skill://test/SKILL.md")
            assert content == "Skill content here"


# ---------------------------------------------------------------------------
# MCPSkillsChatMiddleware tests
# ---------------------------------------------------------------------------


class TestMCPSkillsChatMiddleware:
    @pytest.mark.asyncio
    async def test_injects_skill_content(self) -> None:
        skills = {"task-management": "# Task Management\nBest practices..."}
        mw = MCPSkillsChatMiddleware(skills)
        ctx = _make_chat_context()
        called = False

        async def call_next() -> None:
            nonlocal called
            called = True

        await mw.process(ctx, call_next)

        assert called
        # system(0), skill(1), user(2)
        assert len(ctx.messages) == 3
        injected = ctx.messages[1].text
        assert "[MCP-SKILL]" in injected
        assert "task-management" in injected
        assert "Task Management" in injected

    @pytest.mark.asyncio
    async def test_empty_skills_no_injection(self) -> None:
        mw = MCPSkillsChatMiddleware({})
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)
        assert len(ctx.messages) == 2  # system + user only

    @pytest.mark.asyncio
    async def test_multiple_skills_preserve_order(self) -> None:
        skills = {
            "code-review": "# Code Review",
            "task-management": "# Task Management",
        }
        mw = MCPSkillsChatMiddleware(skills)
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        # system(0), code-review(1), task-management(2), user(3)
        assert len(ctx.messages) == 4
        assert "code-review" in ctx.messages[1].text
        assert "task-management" in ctx.messages[2].text

    @pytest.mark.asyncio
    async def test_custom_label(self) -> None:
        skills = {"test-skill": "Test content"}
        mw = MCPSkillsChatMiddleware(skills, label="[REMOTE]")
        ctx = _make_chat_context()

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        injected = ctx.messages[1].text
        assert injected.startswith("[REMOTE]")

    @pytest.mark.asyncio
    async def test_no_system_message_inserts_at_start(self) -> None:
        skills = {"test-skill": "Content"}
        mw = MCPSkillsChatMiddleware(skills)
        ctx = _make_chat_context(system_text=None)

        async def call_next() -> None:
            pass

        await mw.process(ctx, call_next)

        # skill(0), user(1)
        assert len(ctx.messages) == 2
        assert "[MCP-SKILL]" in ctx.messages[0].text
