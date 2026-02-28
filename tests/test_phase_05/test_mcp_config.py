"""Tests for Phase 5 MCP configuration manager."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from taskflow.mcp.mcp_config import MCPManager


class TestMCPManager:
    def test_init_empty_servers(self) -> None:
        manager = MCPManager(servers={})
        assert manager.get_tools() == []

    def test_init_with_stdio_server(self) -> None:
        servers = {
            "test-server": {
                "type": "stdio",
                "command": "echo",
                "args": ["hello"],
            }
        }
        manager = MCPManager(servers=servers)
        tools = manager.get_tools()
        assert len(tools) == 1

    def test_init_with_http_server(self) -> None:
        servers = {
            "api-server": {
                "type": "http",
                "url": "http://localhost:8080/mcp",
            }
        }
        manager = MCPManager(servers=servers)
        tools = manager.get_tools()
        assert len(tools) == 1

    def test_init_with_multiple_servers(self) -> None:
        servers = {
            "stdio-server": {
                "type": "stdio",
                "command": "echo",
                "args": ["hello"],
            },
            "http-server": {
                "type": "http",
                "url": "http://localhost:8080/mcp",
            },
        }
        manager = MCPManager(servers=servers)
        tools = manager.get_tools()
        assert len(tools) == 2

    def test_add_stdio_at_runtime(self) -> None:
        manager = MCPManager(servers={})
        tool = manager.add_stdio("dynamic-server", "echo", ["test"])
        assert tool is not None
        assert len(manager.get_tools()) == 1

    def test_add_http_at_runtime(self) -> None:
        manager = MCPManager(servers={})
        tool = manager.add_http("dynamic-http", "http://localhost:9090")
        assert tool is not None
        assert len(manager.get_tools()) == 1

    def test_connect_stdio_static(self) -> None:
        tool = MCPManager.connect_stdio("test", "echo", ["hello"])
        assert tool is not None

    def test_connect_http_static(self) -> None:
        tool = MCPManager.connect_http("test", "http://localhost:8080")
        assert tool is not None

    def test_loads_from_config(self) -> None:
        mock_config = {
            "mcp_servers": {
                "fetch": {
                    "type": "stdio",
                    "command": "uvx",
                    "args": ["mcp-server-fetch"],
                }
            }
        }
        with patch("taskflow.mcp.mcp_config.get_config", return_value=mock_config):
            manager = MCPManager()
            tools = manager.get_tools()
            assert len(tools) == 1

    def test_get_tools_returns_copy(self) -> None:
        manager = MCPManager(servers={})
        tools1 = manager.get_tools()
        tools2 = manager.get_tools()
        assert tools1 is not tools2
