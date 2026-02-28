"""Tests for Phase 8: Dynamic Agent Discovery.

Tests the AgentRegistry, SkillsProtocolHandler, MCPInspector,
and AgentDiscoverer components.
"""

from __future__ import annotations

import pytest

from taskflow.discovery.agent_discoverer import (
    AgentDiscoverer,
    DiscoveredCapabilities,
    ToolCapability,
)
from taskflow.discovery.agent_registry import AgentRegistry, MCPServerConfig
from taskflow.discovery.mcp_inspector import InspectionResult, MCPInspector
from taskflow.discovery.skills_protocol import SkillsProtocolHandler


class TestMCPServerConfig:
    """Tests for MCPServerConfig data class."""

    def test_default_values(self) -> None:
        config = MCPServerConfig(name="test")
        assert config.transport == "stdio"
        assert config.command is None
        assert config.args == []
        assert config.url is None
        assert config.env == {}
        assert config.description == ""

    def test_stdio_config(self) -> None:
        config = MCPServerConfig(
            name="fs",
            transport="stdio",
            command="npx",
            args=["-y", "server-fs"],
        )
        assert config.command == "npx"
        assert config.args == ["-y", "server-fs"]

    def test_http_config(self) -> None:
        config = MCPServerConfig(
            name="web",
            transport="streamable-http",
            url="http://localhost:3001/mcp",
        )
        assert config.url == "http://localhost:3001/mcp"


class TestAgentRegistry:
    """Tests for the AgentRegistry."""

    def test_register_and_list(self) -> None:
        registry = AgentRegistry()
        registry.register("server-a", {"transport": "stdio", "command": "cmd-a"})
        registry.register("server-b", {"transport": "stdio", "command": "cmd-b"})
        assert registry.list_registered() == ["server-a", "server-b"]

    def test_register_with_config_object(self) -> None:
        registry = AgentRegistry()
        config = MCPServerConfig(name="test", command="test-cmd")
        registry.register("test", config)
        assert registry.get_config("test").command == "test-cmd"

    def test_unregister(self) -> None:
        registry = AgentRegistry()
        registry.register("server-a", {"transport": "stdio"})
        registry.unregister("server-a")
        assert registry.list_registered() == []

    def test_unregister_unknown_raises(self) -> None:
        registry = AgentRegistry()
        with pytest.raises(KeyError, match="No MCP server registered"):
            registry.unregister("nonexistent")

    def test_get_config(self) -> None:
        registry = AgentRegistry()
        registry.register("fs", {"transport": "stdio", "command": "npx", "args": ["-y", "server"]})
        config = registry.get_config("fs")
        assert config.command == "npx"
        assert config.args == ["-y", "server"]

    def test_get_config_unknown_raises(self) -> None:
        registry = AgentRegistry()
        with pytest.raises(KeyError, match="No MCP server registered"):
            registry.get_config("nonexistent")

    def test_get_agent_unknown_raises(self) -> None:
        registry = AgentRegistry()
        with pytest.raises(KeyError, match="No MCP server registered"):
            registry.get_agent("nonexistent", None)  # type: ignore[arg-type]


class TestSkillsProtocolHandler:
    """Tests for the SkillsProtocolHandler."""

    def test_parse_valid_uri(self) -> None:
        handler = SkillsProtocolHandler()
        host, port, skill = handler.parse_uri("skills://localhost:8080/code-review")
        assert host == "localhost"
        assert port == 8080
        assert skill == "code-review"

    def test_parse_uri_with_ip(self) -> None:
        handler = SkillsProtocolHandler()
        host, port, skill = handler.parse_uri("skills://192.168.1.10:9090/analysis")
        assert host == "192.168.1.10"
        assert port == 9090
        assert skill == "analysis"

    def test_parse_uri_wrong_scheme(self) -> None:
        handler = SkillsProtocolHandler()
        with pytest.raises(ValueError, match="Invalid scheme"):
            handler.parse_uri("http://localhost:8080/test")

    def test_parse_uri_missing_host(self) -> None:
        handler = SkillsProtocolHandler()
        with pytest.raises(ValueError, match="Missing host"):
            handler.parse_uri("skills:///no-host")

    def test_parse_uri_missing_port(self) -> None:
        handler = SkillsProtocolHandler()
        with pytest.raises(ValueError, match="Missing port"):
            handler.parse_uri("skills://localhost/no-port")

    def test_parse_uri_missing_skill(self) -> None:
        handler = SkillsProtocolHandler()
        with pytest.raises(ValueError, match="Missing skill name"):
            handler.parse_uri("skills://localhost:8080/")

    def test_build_uri(self) -> None:
        handler = SkillsProtocolHandler()
        uri = handler.build_uri("myhost", 4000, "my-skill")
        assert uri == "skills://myhost:4000/my-skill"

    def test_roundtrip(self) -> None:
        handler = SkillsProtocolHandler()
        uri = handler.build_uri("example.com", 5555, "task-manager")
        host, port, skill = handler.parse_uri(uri)
        assert host == "example.com"
        assert port == 5555
        assert skill == "task-manager"


class TestMCPInspector:
    """Tests for the MCPInspector."""

    def test_inspection_result_defaults(self) -> None:
        result = InspectionResult()
        assert result.tools == []
        assert result.prompts == []
        assert result.resources == []
        assert result.tool_names == []

    def test_inspection_result_with_tools(self) -> None:
        result = InspectionResult(
            tools=[
                {"name": "read_file", "description": "Read a file"},
                {"name": "write_file", "description": "Write a file"},
            ]
        )
        assert result.tool_names == ["read_file", "write_file"]

    def test_inspection_result_to_dict(self) -> None:
        result = InspectionResult(
            server_info={"name": "test"},
            tools=[{"name": "tool1"}],
        )
        d = result.to_dict()
        assert d["server_info"]["name"] == "test"
        assert len(d["tools"]) == 1

    @pytest.mark.asyncio
    async def test_inspect_stdio(self) -> None:
        inspector = MCPInspector()
        result = await inspector.inspect_stdio("test-command", ["arg1"])
        assert result.server_info["command"] == "test-command"
        assert result.server_info["transport"] == "stdio"

    @pytest.mark.asyncio
    async def test_inspect_http(self) -> None:
        inspector = MCPInspector()
        result = await inspector.inspect_http("http://localhost:3001/mcp")
        assert result.server_info["transport"] == "streamable-http"
        assert result.server_info["url"] == "http://localhost:3001/mcp"

    @pytest.mark.asyncio
    async def test_inspect_and_summarize_requires_arg(self) -> None:
        inspector = MCPInspector()
        with pytest.raises(ValueError, match="Either command or url must be provided"):
            await inspector.inspect_and_summarize()


class TestAgentDiscoverer:
    """Tests for the AgentDiscoverer."""

    @pytest.mark.asyncio
    async def test_discover_stdio(self) -> None:
        discoverer = AgentDiscoverer()
        caps = await discoverer.discover_stdio("npx", ["arg1"], server_name="test-server")
        assert caps.server_name == "test-server"
        assert caps.transport == "stdio"
        assert caps.command == "npx"

    @pytest.mark.asyncio
    async def test_discover_http(self) -> None:
        discoverer = AgentDiscoverer()
        caps = await discoverer.discover_http("http://localhost:3001/mcp", server_name="http-server")
        assert caps.server_name == "http-server"
        assert caps.transport == "streamable-http"

    def test_discovered_capabilities_summary(self) -> None:
        caps = DiscoveredCapabilities(
            server_name="test",
            transport="stdio",
            tools=[
                ToolCapability(name="tool1", description="First tool"),
                ToolCapability(name="tool2", description="Second tool"),
            ],
        )
        assert "test" in caps.summary
        assert "tool1" in caps.summary
        assert "tool2" in caps.summary

    def test_discovered_capabilities_tool_names(self) -> None:
        caps = DiscoveredCapabilities(
            server_name="test",
            transport="stdio",
            tools=[ToolCapability(name="read", description="Read")],
        )
        assert caps.tool_names == ["read"]
