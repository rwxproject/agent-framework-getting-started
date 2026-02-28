"""Discovery pattern — discover MCP server capabilities at runtime.

Demonstrates how to connect to an MCP server, inspect its capabilities,
and create specialist agents based on what is discovered.

Usage:
    uv run python examples/08_dynamic_agents/discovery_pattern.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.config import create_client
from taskflow.discovery.agent_discoverer import AgentDiscoverer


async def main() -> None:
    client = create_client()
    discoverer = AgentDiscoverer()

    print("=== Agent Discovery Pattern ===\n")

    # Discover capabilities of a stdio-based MCP server
    print("Discovering stdio server capabilities...")
    stdio_caps = await discoverer.discover_stdio(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
        server_name="filesystem-server",
    )
    print(f"  Server: {stdio_caps.server_name}")
    print(f"  Transport: {stdio_caps.transport}")
    print(f"  Tools found: {len(stdio_caps.tools)}")
    print(f"  Summary:\n{stdio_caps.summary}")

    # Discover capabilities of an HTTP-based MCP server
    print("\nDiscovering HTTP server capabilities...")
    http_caps = await discoverer.discover_http(
        url="http://localhost:3001/mcp",
        server_name="web-tools-server",
    )
    print(f"  Server: {http_caps.server_name}")
    print(f"  Transport: {http_caps.transport}")

    # Create a specialist agent from discovered capabilities
    print("\nCreating specialist agent from discovered capabilities...")
    specialist = await discoverer.create_specialist(
        client=client,
        capabilities=stdio_caps,
        task_description="Manage files and directories in the /tmp folder.",
    )
    print(f"  Agent name: {specialist.name}")

    print("\n--- Discovery Benefits ---")
    print("  - No hardcoded tool configuration")
    print("  - Runtime capability detection")
    print("  - Automatic agent specialization")
    print("  - Works with any MCP-compliant server")


if __name__ == "__main__":
    asyncio.run(main())
