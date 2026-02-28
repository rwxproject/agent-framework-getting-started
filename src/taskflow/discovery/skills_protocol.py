"""Skills Protocol Handler — custom skills:// URI scheme for MCP discovery.

Implements a URI-based protocol for discovering and connecting to MCP
services. The skills:// scheme encodes host, port, and skill name
for dynamic service resolution.

URI format: skills://host:port/skill-name

Usage:
    from taskflow.discovery.skills_protocol import SkillsProtocolHandler

    handler = SkillsProtocolHandler()
    host, port, skill = handler.parse_uri("skills://localhost:8080/code-review")
    tool = await handler.resolve("skills://localhost:8080/code-review")
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse


@dataclass
class SkillInfo:
    """Information about a discovered skill."""

    name: str
    description: str
    host: str
    port: int
    endpoint: str


class SkillsProtocolHandler:
    """Handles the skills:// URI protocol for MCP service discovery.

    The skills:// protocol provides a standard way to reference and
    connect to MCP servers using a URI scheme:

        skills://host:port/skill-name

    This enables dynamic discovery and connection to MCP-based services
    without hardcoding connection details.
    """

    SCHEME = "skills"

    def parse_uri(self, uri: str) -> tuple[str, int, str]:
        """Parse a skills:// URI into components.

        Args:
            uri: A skills:// URI (e.g., "skills://localhost:8080/code-review").

        Returns:
            Tuple of (host, port, skill_name).

        Raises:
            ValueError: If the URI is malformed or uses the wrong scheme.
        """
        parsed = urlparse(uri)

        if parsed.scheme != self.SCHEME:
            raise ValueError(
                f"Invalid scheme: {parsed.scheme!r}. Expected '{self.SCHEME}://'"
            )

        host = parsed.hostname
        if not host:
            raise ValueError(f"Missing host in URI: {uri!r}")

        port = parsed.port
        if port is None:
            raise ValueError(f"Missing port in URI: {uri!r}")

        # Extract skill name from path (strip leading slash)
        skill_name = parsed.path.lstrip("/")
        if not skill_name:
            raise ValueError(f"Missing skill name in URI: {uri!r}")

        return host, port, skill_name

    async def resolve(self, uri: str) -> Any:
        """Resolve a skills:// URI to an MCP tool.

        Parses the URI, connects to the MCP server, and returns a tool
        configured to communicate with the resolved skill.

        Args:
            uri: A skills:// URI to resolve.

        Returns:
            An MCPStreamableHTTPTool connected to the resolved skill.

        Raises:
            ValueError: If the URI is malformed.
        """
        host, port, skill_name = self.parse_uri(uri)
        url = f"http://{host}:{port}/{skill_name}"

        from agent_framework import MCPStreamableHTTPTool

        return MCPStreamableHTTPTool(url=url)

    async def discover_skills(self, host: str, port: int) -> list[SkillInfo]:
        """Discover all available skills on an MCP server.

        Connects to the server and queries for available tools/skills.

        Args:
            host: Server hostname.
            port: Server port.

        Returns:
            List of SkillInfo describing available skills.
        """
        # In a real implementation, this would connect to the MCP server
        # and query for available tools via the tools/list endpoint
        base_url = f"http://{host}:{port}"
        return [
            SkillInfo(
                name="default",
                description=f"Default skill at {base_url}",
                host=host,
                port=port,
                endpoint=base_url,
            )
        ]

    def build_uri(self, host: str, port: int, skill_name: str) -> str:
        """Build a skills:// URI from components.

        Args:
            host: Server hostname.
            port: Server port.
            skill_name: Name of the skill.

        Returns:
            A formatted skills:// URI string.
        """
        return f"{self.SCHEME}://{host}:{port}/{skill_name}"
