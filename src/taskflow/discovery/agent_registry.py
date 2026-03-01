"""Agent Registry — register MCP server configs and create agents on demand.

Provides a registry pattern for managing agent configurations. MCP server
configs are registered by name, and agents are lazily created when requested.

Usage:
    from taskflow.discovery.agent_registry import AgentRegistry

    registry = AgentRegistry()
    registry.register("filesystem", {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]})

    agent = registry.get_agent("filesystem", client)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from agent_framework import Agent, BaseChatClient


@dataclass
class MCPServerConfig:
    """Configuration for an MCP server.

    Attributes:
        name: Unique name for this server configuration.
        transport: Transport type — "stdio" or "streamable-http".
        command: Command to run for stdio transport.
        args: Arguments for the command.
        url: URL for streamable-http transport.
        env: Environment variables to set when spawning the server.
        description: Human-readable description of the server's capabilities.
    """

    name: str
    transport: str = "stdio"
    command: str | None = None
    args: list[str] = field(default_factory=list)
    url: str | None = None
    env: dict[str, str] = field(default_factory=dict)
    description: str = ""


class AgentRegistry:
    """Registry for MCP server configurations and on-demand agent creation.

    Stores MCP server configs keyed by name and lazily creates Agent instances
    when requested. Agents are cached after first creation.
    """

    def __init__(self) -> None:
        self._configs: dict[str, MCPServerConfig] = {}
        self._agents: dict[str, Agent] = {}

    def register(self, name: str, config: dict[str, Any] | MCPServerConfig) -> None:
        """Register an MCP server configuration.

        Args:
            name: Unique name for the server.
            config: Server configuration as a dict or MCPServerConfig.
        """
        if isinstance(config, dict):
            config = MCPServerConfig(name=name, **config)
        self._configs[name] = config
        # Invalidate cached agent if config changes
        self._agents.pop(name, None)

    def unregister(self, name: str) -> None:
        """Remove a registered MCP server configuration.

        Args:
            name: Name of the server to unregister.

        Raises:
            KeyError: If the name is not registered.
        """
        if name not in self._configs:
            raise KeyError(f"No MCP server registered with name: {name!r}")
        del self._configs[name]
        self._agents.pop(name, None)

    def get_agent(self, name: str, client: BaseChatClient) -> Agent:
        """Get or create an agent for the named MCP server.

        If the agent has not been created yet, it is lazily created
        from the registered configuration and cached.

        Args:
            name: Name of the registered MCP server.
            client: Chat client to use for the agent.

        Returns:
            An Agent configured with the MCP server's tools.

        Raises:
            KeyError: If the name is not registered.
        """
        if name not in self._configs:
            raise KeyError(f"No MCP server registered with name: {name!r}")

        if name not in self._agents:
            config = self._configs[name]
            agent = self._create_agent(config, client)
            self._agents[name] = agent

        return self._agents[name]

    def list_registered(self) -> list[str]:
        """List all registered MCP server names.

        Returns:
            Sorted list of registered server names.
        """
        return sorted(self._configs.keys())

    def get_config(self, name: str) -> MCPServerConfig:
        """Get the configuration for a registered MCP server.

        Args:
            name: Name of the registered server.

        Returns:
            The MCPServerConfig for the named server.

        Raises:
            KeyError: If the name is not registered.
        """
        if name not in self._configs:
            raise KeyError(f"No MCP server registered with name: {name!r}")
        return self._configs[name]

    def _create_agent(self, config: MCPServerConfig, client: BaseChatClient) -> Agent:
        """Create an Agent from an MCP server configuration.

        Args:
            config: The MCP server configuration.
            client: Chat client to use.

        Returns:
            A configured Agent instance.
        """
        instructions = (
            f"You are a specialist agent with access to the '{config.name}' MCP server. "
            f"{config.description}"
        ).strip()

        # Build MCP tool configuration
        mcp_tools = self._build_mcp_tools(config)

        return Agent(
            client=client,
            name=f"{config.name}-agent",
            instructions=instructions,
            tools=mcp_tools if mcp_tools else None,
        )

    def _build_mcp_tools(self, config: MCPServerConfig) -> list[Any]:
        """Build MCP tool specifications from server config.

        Args:
            config: The MCP server configuration.

        Returns:
            List of MCP tool configurations.
        """
        if config.transport == "stdio" and config.command:
            from agent_framework import MCPStdioTool

            return [
                MCPStdioTool(
                    command=config.command,
                    args=config.args,
                    env=config.env if config.env else None,
                )
            ]
        elif config.transport == "streamable-http" and config.url:
            from agent_framework import MCPStreamableHTTPTool

            return [MCPStreamableHTTPTool(name=config.name, url=config.url)]

        return []
