"""Registry pattern — register MCP servers and create agents on demand.

Demonstrates the AgentRegistry for managing multiple MCP server
configurations and lazily creating agents from them.

Usage:
    uv run python examples/08_dynamic_agents/registry_pattern.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.config import create_client
from taskflow.discovery.agent_registry import AgentRegistry


async def main() -> None:
    client = create_client()
    registry = AgentRegistry()

    # Register MCP server configurations
    registry.register("filesystem", {
        "transport": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
        "description": "File system operations on /tmp directory.",
    })

    registry.register("github", {
        "transport": "stdio",
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "your-token-here"},
        "description": "GitHub repository operations.",
    })

    registry.register("web-search", {
        "transport": "streamable-http",
        "url": "http://localhost:3001/mcp",
        "description": "Web search capabilities.",
    })

    # List all registered servers
    print("=== Agent Registry Pattern ===\n")
    print("Registered servers:")
    for name in registry.list_registered():
        config = registry.get_config(name)
        print(f"  - {name} ({config.transport}): {config.description}")

    # Lazily create an agent (only created when first requested)
    print("\nCreating agent for 'filesystem'...")
    fs_agent = registry.get_agent("filesystem", client)
    print(f"  Agent name: {fs_agent.name}")
    print(f"  Agent is cached: {registry.get_agent('filesystem', client) is fs_agent}")

    # Demonstrate that uncreated agents remain lazy
    print(f"\n  'github' agent created: {'github' in registry._agents}")
    print(f"  'web-search' agent created: {'web-search' in registry._agents}")

    print("\n--- Registry Benefits ---")
    print("  - Central configuration management")
    print("  - Lazy agent creation (only when needed)")
    print("  - Agent caching (reuse across requests)")
    print("  - Easy to add/remove MCP servers at runtime")


if __name__ == "__main__":
    asyncio.run(main())
