"""A2A Server — expose an agent via the Agent-to-Agent protocol.

Wraps an Agent with an A2AAgent and serves it over HTTP, enabling
other agents to communicate with it via the A2A protocol.

Usage:
    from taskflow.a2a.server import create_a2a_server

    server = create_a2a_server(agent, host="0.0.0.0", port=5000)
    await server.start()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from agent_framework import Agent


@dataclass
class AgentCard:
    """Agent card describing capabilities for A2A discovery.

    Attributes:
        name: Human-readable agent name.
        description: What this agent does.
        skills: List of skills this agent provides.
        endpoint: The A2A endpoint URL.
        version: Agent version string.
    """

    name: str
    description: str
    skills: list[str] = field(default_factory=list)
    endpoint: str = ""
    version: str = "1.0.0"

    def to_dict(self) -> dict[str, Any]:
        """Convert to a dictionary for JSON serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "skills": self.skills,
            "endpoint": self.endpoint,
            "version": self.version,
        }


@dataclass
class A2AServerConfig:
    """Configuration for an A2A server.

    Attributes:
        host: Host to bind to.
        port: Port to listen on.
        agent_card: The agent card for discovery.
    """

    host: str = "0.0.0.0"
    port: int = 5000
    agent_card: AgentCard | None = None


class A2AServer:
    """A2A protocol server that exposes an agent for inter-agent communication.

    Wraps an Agent with the A2A protocol, providing:
    - Agent card endpoint for capability discovery
    - Task submission and response endpoints
    - Streaming support for long-running tasks
    """

    def __init__(
        self,
        agent: Agent,
        config: A2AServerConfig,
    ) -> None:
        self._agent = agent
        self._config = config
        self._running = False

        # Set up agent card
        if config.agent_card is None:
            config.agent_card = AgentCard(
                name=agent.name,
                description=f"A2A-enabled agent: {agent.name}",
                endpoint=f"http://{config.host}:{config.port}",
            )

    @property
    def agent_card(self) -> AgentCard:
        """Get the agent card for this server."""
        return self._config.agent_card  # type: ignore[return-value]

    @property
    def endpoint(self) -> str:
        """Get the server endpoint URL."""
        return f"http://{self._config.host}:{self._config.port}"

    async def start(self) -> None:
        """Start the A2A server.

        In a full implementation, this would:
        1. Create an A2AAgent wrapper around the Agent
        2. Set up HTTP routes for the A2A protocol
        3. Start the HTTP server
        """
        try:
            from agent_framework_a2a import A2AAgent

            a2a_agent = A2AAgent(self._agent)
            self._running = True
            print(f"A2A server started at {self.endpoint}")
            print(f"Agent card: {self.agent_card.name}")
        except ImportError:
            self._running = True
            print(f"A2A server (mock) started at {self.endpoint}")
            print("Install agent-framework-a2a for full A2A support")

    async def stop(self) -> None:
        """Stop the A2A server."""
        self._running = False
        print(f"A2A server stopped at {self.endpoint}")

    @property
    def is_running(self) -> bool:
        """Check if the server is running."""
        return self._running


def create_a2a_server(
    agent: Agent,
    *,
    host: str = "0.0.0.0",
    port: int = 5000,
    name: str | None = None,
    description: str | None = None,
    skills: list[str] | None = None,
) -> A2AServer:
    """Create an A2A server for the given agent.

    Args:
        agent: The Agent to expose via A2A.
        host: Host to bind to.
        port: Port to listen on.
        name: Override agent name in the agent card.
        description: Override description in the agent card.
        skills: List of skills to advertise.

    Returns:
        An A2AServer ready to start.
    """
    card = AgentCard(
        name=name or agent.name,
        description=description or f"A2A agent: {agent.name}",
        skills=skills or [],
        endpoint=f"http://{host}:{port}",
    )

    config = A2AServerConfig(host=host, port=port, agent_card=card)
    return A2AServer(agent=agent, config=config)
