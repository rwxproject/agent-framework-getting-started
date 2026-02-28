"""MCP server connection manager.

Reads MCP server definitions from ``taskflow.config.yaml`` and provides
a single place to create and manage MCP tool connections.
"""

from __future__ import annotations

from typing import Any

from agent_framework import MCPStdioTool, MCPStreamableHTTPTool

from taskflow.config import get_config


class MCPManager:
    """Manages MCP server connections for TaskFlow agents.

    Usage::

        manager = MCPManager()             # loads from config
        manager = MCPManager(servers={...}) # explicit config

        tools = manager.get_tools()
        agent = Agent(client=client, tools=tools, ...)
    """

    def __init__(self, servers: dict[str, dict[str, Any]] | None = None) -> None:
        if servers is not None:
            self._servers = servers
        else:
            config = get_config()
            self._servers: dict[str, dict[str, Any]] = config.get("mcp_servers", {})

        self._tools: list[MCPStdioTool | MCPStreamableHTTPTool] = []
        self._build_tools()

    def _build_tools(self) -> None:
        """Instantiate MCP tool objects from server config."""
        for name, spec in self._servers.items():
            server_type = spec.get("type", "stdio")
            if server_type == "stdio":
                self._tools.append(
                    self.connect_stdio(
                        name=name,
                        command=spec["command"],
                        args=spec.get("args", []),
                    )
                )
            elif server_type in ("http", "streamable_http"):
                self._tools.append(
                    self.connect_http(
                        name=name,
                        url=spec["url"],
                    )
                )

    @staticmethod
    def connect_stdio(name: str, command: str, args: list[str] | None = None) -> MCPStdioTool:
        """Create a stdio-based MCP tool connection.

        Args:
            name: Logical name for the MCP server.
            command: Command to run (e.g., ``"uvx"``).
            args: Command arguments (e.g., ``["mcp-server-fetch"]``).
        """
        return MCPStdioTool(name=name, command=command, args=args or [])

    @staticmethod
    def connect_http(name: str, url: str) -> MCPStreamableHTTPTool:
        """Create an HTTP-based MCP tool connection.

        Args:
            name: Logical name for the MCP server.
            url: URL of the streamable HTTP MCP server.
        """
        return MCPStreamableHTTPTool(name=name, url=url)

    def get_tools(self) -> list[MCPStdioTool | MCPStreamableHTTPTool]:
        """Return all configured MCP tools."""
        return list(self._tools)

    def add_stdio(self, name: str, command: str, args: list[str] | None = None) -> MCPStdioTool:
        """Add a stdio MCP tool at runtime."""
        tool = self.connect_stdio(name, command, args)
        self._tools.append(tool)
        return tool

    def add_http(self, name: str, url: str) -> MCPStreamableHTTPTool:
        """Add an HTTP MCP tool at runtime."""
        tool = self.connect_http(name, url)
        self._tools.append(tool)
        return tool
