---
name: launch-devui
description: Launch the DevUI testing server for interactive agent development
---

# /launch-devui

Launch the Agent Framework DevUI for interactive testing and debugging of agents.

## Steps

1. Install DevUI dependencies:
   ```
   uv sync --extra devui
   ```

2. Generate a DevUI entry point if one does not exist at `src/taskflow/hosting/devui_server.py`:

```python
from __future__ import annotations

from agent_framework import Agent
from agent_framework_devui import DevUI
from taskflow.config import create_client


def create_devui_app():
    """Create DevUI app with registered agents."""
    client = create_client()

    # Register agents to expose in the DevUI
    agents = []

    # Discover agents from src/taskflow/agents/
    # Add each agent you want to test:
    # agents.append(Agent(name="...", instructions="...", chat_client=client, tools=[...]))

    devui = DevUI(agents=agents)
    return devui.as_app()


def main():
    import uvicorn
    app = create_devui_app()
    uvicorn.run(app, host="127.0.0.1", port=4000)


if __name__ == "__main__":
    main()
```

3. Add a script entry to `pyproject.toml` if not present:
   ```toml
   [project.scripts]
   taskflow-devui = "taskflow.hosting.devui_server:main"
   ```

4. Launch the server:
   ```
   uv run taskflow-devui
   ```

5. Inform the user:
   - DevUI is available at http://127.0.0.1:4000
   - They can interact with registered agents in a chat interface
   - Tool calls and middleware execution are visible in the UI
   - Hot-reload is not automatic; restart the server after code changes
