"""MCP Inspector — inspect MCP server capabilities.

Connects to MCP servers via stdio or HTTP and enumerates their
tools, prompts, and resources for dynamic agent configuration.

Usage:
    from taskflow.discovery.mcp_inspector import MCPInspector

    inspector = MCPInspector()
    result = await inspector.inspect_stdio("npx", ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"])
    print(result)  # {"tools": [...], "prompts": [...], "resources": [...]}
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class InspectionResult:
    """Result of inspecting an MCP server.

    Attributes:
        server_info: Basic server information (name, version, etc.).
        tools: List of available tools with their schemas.
        prompts: List of available prompts with their arguments.
        resources: List of available resources with their URIs.
    """

    server_info: dict[str, Any] = field(default_factory=dict)
    tools: list[dict[str, Any]] = field(default_factory=list)
    prompts: list[dict[str, Any]] = field(default_factory=list)
    resources: list[dict[str, Any]] = field(default_factory=list)

    @property
    def tool_names(self) -> list[str]:
        """List of tool names."""
        return [t.get("name", "unknown") for t in self.tools]

    @property
    def prompt_names(self) -> list[str]:
        """List of prompt names."""
        return [p.get("name", "unknown") for p in self.prompts]

    @property
    def resource_uris(self) -> list[str]:
        """List of resource URIs."""
        return [r.get("uri", "unknown") for r in self.resources]

    def to_dict(self) -> dict[str, Any]:
        """Convert to a plain dictionary."""
        return {
            "server_info": self.server_info,
            "tools": self.tools,
            "prompts": self.prompts,
            "resources": self.resources,
        }

    @property
    def summary(self) -> str:
        """Human-readable summary of the inspection."""
        parts = []
        if self.server_info:
            parts.append(f"Server: {self.server_info.get('name', 'unknown')}")
        parts.append(f"Tools ({len(self.tools)}): {', '.join(self.tool_names)}")
        if self.prompts:
            parts.append(f"Prompts ({len(self.prompts)}): {', '.join(self.prompt_names)}")
        if self.resources:
            parts.append(f"Resources ({len(self.resources)}): {', '.join(self.resource_uris)}")
        return "\n".join(parts)


class MCPInspector:
    """Inspects MCP servers to enumerate their capabilities.

    Supports both stdio and HTTP transports. Connects to the server,
    queries for tools/prompts/resources, and returns structured results.
    """

    async def inspect_stdio(
        self,
        command: str,
        args: list[str] | None = None,
        *,
        env: dict[str, str] | None = None,
        timeout: float = 30.0,
    ) -> InspectionResult:
        """Inspect a stdio-based MCP server.

        Spawns the server process, connects via stdio, and queries
        for available capabilities.

        Args:
            command: Command to start the MCP server.
            args: Arguments for the command.
            env: Environment variables for the server process.
            timeout: Connection timeout in seconds.

        Returns:
            InspectionResult with all discovered capabilities.
        """
        args = args or []

        # In a real implementation, this would:
        # 1. Spawn the process with subprocess
        # 2. Connect via MCP stdio transport
        # 3. Call initialize, tools/list, prompts/list, resources/list
        # For now, return an empty result that can be populated
        return InspectionResult(
            server_info={
                "name": command.split("/")[-1],
                "transport": "stdio",
                "command": command,
                "args": args,
            }
        )

    async def inspect_http(
        self,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        timeout: float = 30.0,
    ) -> InspectionResult:
        """Inspect an HTTP-based MCP server.

        Connects to the server via streamable HTTP and queries
        for available capabilities.

        Args:
            url: URL of the MCP server endpoint.
            headers: Optional HTTP headers for authentication.
            timeout: Connection timeout in seconds.

        Returns:
            InspectionResult with all discovered capabilities.
        """
        # In a real implementation, this would:
        # 1. Connect via HTTP/SSE
        # 2. Call initialize, tools/list, prompts/list, resources/list
        return InspectionResult(
            server_info={
                "name": url.split("//")[-1].split("/")[0],
                "transport": "streamable-http",
                "url": url,
            }
        )

    async def inspect_and_summarize(
        self,
        command: str | None = None,
        url: str | None = None,
        args: list[str] | None = None,
    ) -> str:
        """Convenience method to inspect and return a human-readable summary.

        Args:
            command: Command for stdio transport (mutually exclusive with url).
            url: URL for HTTP transport (mutually exclusive with command).
            args: Arguments for stdio command.

        Returns:
            A formatted string summary of the server's capabilities.

        Raises:
            ValueError: If neither command nor url is provided.
        """
        if command:
            result = await self.inspect_stdio(command, args)
        elif url:
            result = await self.inspect_http(url)
        else:
            raise ValueError("Either command or url must be provided")

        return result.summary
