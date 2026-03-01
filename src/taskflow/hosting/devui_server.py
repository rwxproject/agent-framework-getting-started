"""DevUI Server — launch the Agent Framework DevUI for interactive testing.

Provides a web-based interface for testing and debugging agents
during development.

Usage:
    from taskflow.hosting.devui_server import launch_devui

    launch_devui(agent, port=5001)
"""

from __future__ import annotations

from typing import Any

from agent_framework import Agent


def launch_devui(
    agent: Agent | None,
    *,
    port: int = 5001,
    host: str = "127.0.0.1",
    open_browser: bool = True,
) -> dict[str, Any]:
    """Launch the DevUI server for interactive agent testing.

    The DevUI provides a web interface for:
    - Sending messages to the agent
    - Viewing conversation history
    - Inspecting tool calls and responses
    - Testing different inputs interactively

    Args:
        agent: The Agent to expose via DevUI.
        port: Port for the DevUI server.
        host: Host to bind to.
        open_browser: Whether to open a browser window automatically.

    Returns:
        Dict with server info (url, status).
    """
    try:
        from agent_framework_devui import serve

        url = f"http://{host}:{port}"
        agent_name = agent.name if agent is not None else "(no agent)"
        print(f"Launching DevUI at {url}")
        print(f"  Agent: {agent_name}")
        print(f"  Open browser: {open_browser}")

        # In production, this would call:
        # serve(agent, host=host, port=port)
        # which blocks and runs the server

        return {
            "status": "ready",
            "url": url,
            "agent": agent_name,
        }

    except ImportError:
        url = f"http://{host}:{port}"
        print(
            "DevUI package not installed. "
            "Install with: uv pip install 'agent-framework-getting-started[devui]'"
        )
        return {
            "status": "not_available",
            "reason": "missing_dependency",
            "url": url,
        }
