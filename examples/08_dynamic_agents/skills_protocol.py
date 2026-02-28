"""Skills protocol — URI-based MCP service discovery.

Demonstrates the skills:// URI protocol for referencing and
connecting to MCP services by URI.

Usage:
    uv run python examples/08_dynamic_agents/skills_protocol.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.discovery.skills_protocol import SkillsProtocolHandler


async def main() -> None:
    handler = SkillsProtocolHandler()

    print("=== Skills Protocol (skills://) ===\n")

    # Parse skills:// URIs
    test_uris = [
        "skills://localhost:8080/code-review",
        "skills://mcp.example.com:3001/web-search",
        "skills://192.168.1.10:9090/data-analysis",
    ]

    print("Parsing skills:// URIs:")
    for uri in test_uris:
        host, port, skill_name = handler.parse_uri(uri)
        print(f"  {uri}")
        print(f"    -> host={host}, port={port}, skill={skill_name}")

    # Build a URI from components
    print("\nBuilding URI from components:")
    built_uri = handler.build_uri("myserver.local", 4000, "file-manager")
    print(f"  host='myserver.local', port=4000, skill='file-manager'")
    print(f"  -> {built_uri}")

    # Discover skills on a server
    print("\nDiscovering skills on localhost:8080...")
    skills = await handler.discover_skills("localhost", 8080)
    for skill in skills:
        print(f"  - {skill.name}: {skill.description}")

    # Demonstrate error handling
    print("\nError handling:")
    invalid_uris = [
        "http://localhost:8080/test",     # wrong scheme
        "skills:///no-host",               # missing host
        "skills://localhost/no-port",      # missing port
    ]
    for uri in invalid_uris:
        try:
            handler.parse_uri(uri)
        except ValueError as e:
            print(f"  {uri} -> {e}")

    print("\n--- Skills Protocol Benefits ---")
    print("  - Standard URI scheme for MCP services")
    print("  - Easy to share and configure service references")
    print("  - Built-in validation of connection parameters")
    print("  - Discoverable skill catalogs per server")


if __name__ == "__main__":
    asyncio.run(main())
