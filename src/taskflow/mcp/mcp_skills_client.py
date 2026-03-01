"""MCP Skills Client — discovers tools and skill resources from a remote MCP server."""

from __future__ import annotations

from dataclasses import dataclass, field

from agent_framework import MCPStreamableHTTPTool


@dataclass
class MCPDiscoveryResult:
    """Result of MCP server discovery containing tools and skill content."""

    tools: list[MCPStreamableHTTPTool] = field(default_factory=list)
    skills: dict[str, str] = field(default_factory=dict)


class MCPSkillsClient:
    """Client that discovers both tools and skill resources from a remote MCP server.

    Bridges two client types:
    - ``MCPStreamableHTTPTool`` auto-discovers tools for the agent framework but
      does NOT discover resources.
    - ``fastmcp.Client`` discovers resources but returns raw content.

    This class combines both to provide a unified discovery interface.

    Usage::

        client = MCPSkillsClient("http://localhost:8000/mcp")
        result = await client.discover()
        # result.tools  -> list of MCPStreamableHTTPTool
        # result.skills -> dict of skill_name -> markdown content
    """

    def __init__(self, url: str, name: str = "mcp-skills") -> None:
        self.url = url
        self.name = name

    async def discover(self) -> MCPDiscoveryResult:
        """Connect to the MCP server and discover tools and skill resources.

        Returns:
            MCPDiscoveryResult with .tools and .skills populated.
        """
        from fastmcp import Client

        tools = [MCPStreamableHTTPTool(name=self.name, url=self.url)]

        skills: dict[str, str] = {}
        async with Client(self.url) as client:
            resources = await client.list_resources()
            for resource in resources:
                uri = str(resource.uri)
                # Only read skill:// resources (not bundle:// etc.)
                if uri.startswith("skill://"):
                    content = await client.read_resource(uri)
                    # Extract skill name from URI: skill://skill-name/SKILL.md -> skill-name
                    parts = uri.replace("skill://", "").split("/")
                    skill_name = parts[0] if parts else uri
                    # read_resource returns a list of content items
                    if content:
                        text = str(content[0] if isinstance(content, list) else content)
                        skills[skill_name] = text

        return MCPDiscoveryResult(tools=tools, skills=skills)

    async def get_skill_content(self, resource_uri: str) -> str:
        """Read a single skill resource content.

        Args:
            resource_uri: The skill:// URI to read.

        Returns:
            The skill content as a string.
        """
        from fastmcp import Client

        async with Client(self.url) as client:
            content = await client.read_resource(resource_uri)
            if content:
                return str(content[0] if isinstance(content, list) else content)
            return ""

    def get_tools(self) -> list[MCPStreamableHTTPTool]:
        """Return agent-framework compatible MCP tools.

        Returns a single MCPStreamableHTTPTool that auto-discovers all
        tools from the remote server.
        """
        return [MCPStreamableHTTPTool(name=self.name, url=self.url)]
