"""Declarative workflow — load a workflow definition from YAML.

Demonstrates loading a workflow pipeline configuration from a YAML
file, providing a code-free way to define processing pipelines.

Usage:
    uv run python examples/09_a2a_declarative/declarative_workflow.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

YAML_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "src"
    / "taskflow"
    / "declarative"
    / "workflows"
    / "task_pipeline.yaml"
)


def load_workflow_from_yaml(yaml_path: Path) -> dict:
    """Load a workflow definition from a YAML file.

    Args:
        yaml_path: Path to the YAML workflow definition.

    Returns:
        Parsed workflow configuration dictionary.
    """
    with open(yaml_path) as f:
        return yaml.safe_load(f)


def display_workflow_graph(workflow_def: dict) -> None:
    """Display the workflow graph in a readable format."""
    executors = workflow_def.get("executors", {})
    edges = workflow_def.get("edges", [])

    print("  Executors:")
    for name, config in executors.items():
        print(f"    [{name}] ({config.get('type', 'unknown')}): {config.get('description', '')}")

    print("\n  Edges:")
    for edge in edges:
        if edge.get("type") == "switch":
            print(f"    {edge['from']} -> (switch)")
            for case in edge.get("cases", []):
                print(f"      if {case['condition']} -> {case['to']}")
            if "default" in edge:
                print(f"      default -> {edge['default']}")
        else:
            print(f"    {edge['from']} -> {edge['to']}")


async def main() -> None:
    print("=== Declarative Workflow (YAML) ===\n")

    # Load workflow definition from YAML
    workflow_def = load_workflow_from_yaml(YAML_PATH)

    print(f"Loaded workflow definition from: {YAML_PATH.name}")
    print(f"  Name:        {workflow_def['name']}")
    print(f"  Type:        {workflow_def['type']}")
    print(f"  Description: {workflow_def.get('description', 'N/A')}")
    print(f"  Start:       {workflow_def['start']}")
    print()

    # Display the workflow graph
    display_workflow_graph(workflow_def)

    print(f"\n  Settings:")
    for key, value in workflow_def.get("settings", {}).items():
        print(f"    {key}: {value}")

    print("\n--- Declarative Workflow Benefits ---")
    print("  - Define pipelines without writing Python code")
    print("  - Visual workflow graph from YAML structure")
    print("  - Easy to modify routing and executor configuration")
    print("  - Support for agent-framework-declarative package")
    print("  - Composable with programmatic workflows")


if __name__ == "__main__":
    asyncio.run(main())
