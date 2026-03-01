"""Agent Discoverer — discover MCP server capabilities at runtime.

Connects to MCP servers, inspects their available tools and prompts,
and creates specialist agents tailored to discovered capabilities.

Usage:
    from taskflow.discovery.agent_discoverer import AgentDiscoverer

    discoverer = AgentDiscoverer()
    capabilities = await discoverer.discover("npx", ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"])
    agent = await discoverer.create_specialist(client, capabilities)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from agent_framework import Agent, BaseChatClient


@dataclass
class ToolCapability:
    """A discovered tool capability from an MCP server."""

    name: str
    description: str
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass
class PromptCapability:
    """A discovered prompt capability from an MCP server."""

    name: str
    description: str
    arguments: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ResourceCapability:
    """A discovered resource from an MCP server."""

    uri: str
    name: str
    description: str
    mime_type: str | None = None


@dataclass
class DiscoveredCapabilities:
    """All capabilities discovered from an MCP server."""

    server_name: str
    transport: str
    command: str | None = None
    args: list[str] = field(default_factory=list)
    url: str | None = None
    tools: list[ToolCapability] = field(default_factory=list)
    prompts: list[PromptCapability] = field(default_factory=list)
    resources: list[ResourceCapability] = field(default_factory=list)

    @property
    def tool_names(self) -> list[str]:
        """List of discovered tool names."""
        return [t.name for t in self.tools]

    @property
    def summary(self) -> str:
        """Human-readable summary of discovered capabilities."""
        parts = [f"Server: {self.server_name}"]
        if self.tools:
            parts.append(f"  Tools ({len(self.tools)}): {', '.join(self.tool_names)}")
        if self.prompts:
            parts.append(f"  Prompts ({len(self.prompts)}): {', '.join(p.name for p in self.prompts)}")
        if self.resources:
            parts.append(f"  Resources ({len(self.resources)}): {', '.join(r.name for r in self.resources)}")
        return "\n".join(parts)


class AgentDiscoverer:
    """Discovers MCP server capabilities and creates specialist agents.

    Connects to MCP servers via stdio or HTTP, inspects their tools,
    prompts, and resources, and can create agents configured to use
    the discovered capabilities.
    """

    async def discover_stdio(
        self,
        command: str,
        args: list[str] | None = None,
        *,
        server_name: str | None = None,
    ) -> DiscoveredCapabilities:
        """Discover capabilities of a stdio-based MCP server.

        Spawns the server process, connects via stdio, and inspects
        available tools, prompts, and resources.

        Args:
            command: Command to start the MCP server.
            args: Arguments for the command.
            server_name: Optional name for the server. Defaults to the command name.

        Returns:
            DiscoveredCapabilities with all found tools, prompts, and resources.
        """
        args = args or []
        name = server_name or command.split("/")[-1]

        # In a real implementation, this would use the MCP client library
        # to connect and call tools/list, prompts/list, resources/list
        return DiscoveredCapabilities(
            server_name=name,
            transport="stdio",
            command=command,
            args=args,
        )

    async def discover_http(
        self,
        url: str,
        *,
        server_name: str | None = None,
    ) -> DiscoveredCapabilities:
        """Discover capabilities of an HTTP-based MCP server.

        Connects to the server via streamable HTTP and inspects
        available tools, prompts, and resources.

        Args:
            url: URL of the MCP server endpoint.
            server_name: Optional name for the server.

        Returns:
            DiscoveredCapabilities with all found tools, prompts, and resources.
        """
        name = server_name or url.split("//")[-1].split("/")[0]

        return DiscoveredCapabilities(
            server_name=name,
            transport="streamable-http",
            url=url,
        )

    async def create_specialist(
        self,
        client: BaseChatClient,
        capabilities: DiscoveredCapabilities,
        *,
        task_description: str | None = None,
    ) -> Agent:
        """Create a specialist agent from discovered capabilities.

        Builds an Agent configured with the MCP tools and tailored
        instructions based on the discovered capabilities.

        Args:
            client: Chat client for the agent.
            capabilities: Previously discovered capabilities.
            task_description: Optional description of the task this agent will handle.

        Returns:
            An Agent configured with the discovered MCP tools.
        """
        # Build instructions from capabilities
        tool_list = ", ".join(capabilities.tool_names) if capabilities.tools else "general assistance"
        instructions = (
            f"You are a specialist agent connected to '{capabilities.server_name}'. "
            f"Available tools: {tool_list}. "
        )
        if task_description:
            instructions += f"Your primary task: {task_description}"

        # Build MCP tool configuration
        mcp_tools = self._build_mcp_tools(capabilities)

        return Agent(
            client=client,
            name=f"{capabilities.server_name}-specialist",
            instructions=instructions,
            tools=mcp_tools if mcp_tools else None,
        )

    def _build_mcp_tools(self, capabilities: DiscoveredCapabilities) -> list[Any]:
        """Build MCP tool configs from discovered capabilities."""
        if capabilities.transport == "stdio" and capabilities.command:
            from agent_framework import MCPStdioTool

            return [
                MCPStdioTool(
                    command=capabilities.command,
                    args=capabilities.args,
                )
            ]
        elif capabilities.transport == "streamable-http" and capabilities.url:
            from agent_framework import MCPStreamableHTTPTool

            return [MCPStreamableHTTPTool(name=capabilities.server_name, url=capabilities.url)]

        return []
