"""Declarative agent — load an agent definition from YAML.

Demonstrates loading an agent configuration from a YAML file,
which separates agent definition from code.

Usage:
    uv run python examples/09_a2a_declarative/declarative_agent.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

from taskflow.config import create_client

YAML_PATH = Path(__file__).resolve().parent.parent.parent / "src" / "taskflow" / "declarative" / "agents" / "task_agent.yaml"


def load_agent_from_yaml(yaml_path: Path) -> dict:
    """Load an agent definition from a YAML file.

    Args:
        yaml_path: Path to the YAML agent definition.

    Returns:
        Parsed agent configuration dictionary.
    """
    with open(yaml_path) as f:
        return yaml.safe_load(f)


async def main() -> None:
    print("=== Declarative Agent (YAML) ===\n")

    # Load agent definition from YAML
    agent_def = load_agent_from_yaml(YAML_PATH)

    print(f"Loaded agent definition from: {YAML_PATH.name}")
    print(f"  Name:         {agent_def['name']}")
    print(f"  Type:         {agent_def['type']}")
    print(f"  Description:  {agent_def.get('description', 'N/A')}")
    print(f"  Provider:     {agent_def['client']['provider']}")
    print(f"  Tools:        {len(agent_def.get('tools', []))}")
    for tool in agent_def.get("tools", []):
        print(f"    - {tool}")

    # Create the agent from the YAML definition
    provider = agent_def["client"]["provider"]
    client = create_client(provider)

    from agent_framework import Agent

    agent = Agent(
        client=client,
        name=agent_def["name"],
        instructions=agent_def.get("instructions", ""),
    )

    print(f"\n  Agent created: {agent.name}")

    print("\n--- Declarative Agent Benefits ---")
    print("  - Separation of configuration from code")
    print("  - Easy to modify without code changes")
    print("  - Version-controllable YAML definitions")
    print("  - Shareable agent blueprints")
    print("  - Support for agent-framework-declarative package")


if __name__ == "__main__":
    asyncio.run(main())
