---
name: add-a2a-endpoint
description: Set up an A2A protocol endpoint to expose an agent for cross-framework interop
---

# /add-a2a-endpoint

Set up an Agent-to-Agent (A2A) protocol endpoint. This exposes an agent as an A2A-compliant service that other frameworks can call.

## Steps

1. Ensure the A2A package is installed:
   ```
   uv sync --extra a2a
   ```

2. Ask the user for:
   - Which existing agent to expose (or create a new one)
   - Endpoint path (default: `/a2a`)
   - Port (default: `8000`)
   - Agent card metadata (name, description, capabilities)

3. Generate the A2A endpoint in `src/taskflow/a2a/`:

```python
from __future__ import annotations

from agent_framework import Agent
from agent_framework_a2a import A2AAgent
from taskflow.config import create_client


def create_a2a_agent() -> A2AAgent:
    """Create an A2A-compliant agent endpoint."""
    client = create_client()

    agent = Agent(
        name="<agent-name>",
        instructions="<agent instructions>",
        chat_client=client,
        tools=[<tools>],
    )

    return A2AAgent(
        agent=agent,
        name="<display-name>",
        description="<what this agent does>",
        capabilities=["<capability-1>", "<capability-2>"],
    )
```

4. Generate a server entry point in `src/taskflow/hosting/`:

```python
from __future__ import annotations

import uvicorn
from taskflow.a2a.<module> import create_a2a_agent


def main():
    a2a_agent = create_a2a_agent()
    app = a2a_agent.as_app()
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
```

5. Add a script entry to `pyproject.toml`:
   ```toml
   [project.scripts]
   taskflow-a2a = "taskflow.hosting.<module>:main"
   ```

6. Create a test in `tests/test_phase_09/` that verifies the agent card and basic A2A protocol compliance.

7. Show the user how to test the endpoint:
   ```
   uv run taskflow-a2a
   # In another terminal:
   curl http://localhost:8000/.well-known/agent.json
   ```
