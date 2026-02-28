"""A2A Client — connect to agents via the Agent-to-Agent protocol.

Provides a client for communicating with A2A-enabled agents over HTTP.

Usage:
    from taskflow.a2a.client import A2AClient

    client = A2AClient()
    await client.connect("http://localhost:5000")
    response = await client.send_task("Create a new project plan")
    card = await client.get_agent_card()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class A2AResponse:
    """Response from an A2A agent.

    Attributes:
        task_id: Unique identifier for this task.
        status: Current status ("completed", "in_progress", "failed").
        result: The agent's response text.
        metadata: Additional response metadata.
    """

    task_id: str
    status: str
    result: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class A2AAgentCard:
    """Agent card retrieved from an A2A endpoint.

    Attributes:
        name: Agent name.
        description: What the agent does.
        skills: List of skills the agent provides.
        endpoint: The A2A endpoint URL.
        version: Agent version.
    """

    name: str
    description: str
    skills: list[str] = field(default_factory=list)
    endpoint: str = ""
    version: str = "1.0.0"


class A2AClient:
    """Client for communicating with A2A-enabled agents.

    Connects to an A2A endpoint, retrieves agent cards for capability
    discovery, and sends tasks for processing.
    """

    def __init__(self) -> None:
        self._endpoint: str | None = None
        self._agent_card: A2AAgentCard | None = None
        self._connected = False

    @property
    def is_connected(self) -> bool:
        """Check if the client is connected to an A2A endpoint."""
        return self._connected

    @property
    def endpoint(self) -> str | None:
        """Get the connected endpoint URL."""
        return self._endpoint

    async def connect(self, url: str) -> None:
        """Connect to an A2A agent endpoint.

        Args:
            url: The A2A endpoint URL (e.g., "http://localhost:5000").

        Raises:
            ConnectionError: If the connection fails.
        """
        self._endpoint = url.rstrip("/")
        self._connected = True

        # In a real implementation, this would:
        # 1. Fetch the agent card from /.well-known/agent.json
        # 2. Validate the agent supports A2A protocol
        # 3. Set up session/auth if required
        self._agent_card = A2AAgentCard(
            name="remote-agent",
            description="A2A-enabled remote agent",
            endpoint=self._endpoint,
        )

    async def disconnect(self) -> None:
        """Disconnect from the A2A endpoint."""
        self._endpoint = None
        self._agent_card = None
        self._connected = False

    async def get_agent_card(self) -> A2AAgentCard:
        """Retrieve the agent card from the connected endpoint.

        Returns:
            The agent's capability card.

        Raises:
            RuntimeError: If not connected to an endpoint.
        """
        if not self._connected or self._agent_card is None:
            raise RuntimeError("Not connected to an A2A endpoint. Call connect() first.")
        return self._agent_card

    async def send_task(self, message: str, *, metadata: dict[str, Any] | None = None) -> A2AResponse:
        """Send a task to the connected A2A agent.

        Args:
            message: The task message to send.
            metadata: Optional metadata to include with the task.

        Returns:
            The agent's response.

        Raises:
            RuntimeError: If not connected to an endpoint.
        """
        if not self._connected:
            raise RuntimeError("Not connected to an A2A endpoint. Call connect() first.")

        # In a real implementation, this would:
        # 1. POST the task to the A2A tasks endpoint
        # 2. Wait for or poll for the response
        # 3. Handle streaming responses if supported
        task_id = f"task-{hash(message) % 10000:04d}"

        return A2AResponse(
            task_id=task_id,
            status="completed",
            result=f"[A2A Response] Processed: {message}",
            metadata=metadata or {},
        )

    async def send_task_streaming(
        self, message: str, *, metadata: dict[str, Any] | None = None
    ) -> Any:
        """Send a task and get streaming responses.

        Args:
            message: The task message to send.
            metadata: Optional metadata to include with the task.

        Yields:
            Partial responses as they arrive.

        Raises:
            RuntimeError: If not connected to an endpoint.
        """
        if not self._connected:
            raise RuntimeError("Not connected to an A2A endpoint. Call connect() first.")

        # In a real implementation, this would use SSE or WebSocket
        # for streaming responses
        response = await self.send_task(message, metadata=metadata)
        yield response
