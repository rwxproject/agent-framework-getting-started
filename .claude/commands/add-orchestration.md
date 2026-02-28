---
name: add-orchestration
description: Add a multi-agent orchestration pattern to the project
---

# /add-orchestration

Generate a multi-agent orchestration. Ask the user which pattern and what agents are involved.

## Steps

1. Ask the user for:
   - Pattern: sequential, concurrent, handoff, groupchat, or magentic
   - Number of agents and their roles
   - What the orchestration should accomplish

2. Ensure the orchestrations package is installed:
   ```
   uv sync --extra orchestrations
   ```

3. Generate agent definitions and orchestration in `src/taskflow/orchestrations/`:

### Sequential Example

```python
from __future__ import annotations

from agent_framework import Agent
from agent_framework_orchestrations import SequentialBuilder
from taskflow.config import create_client


def create_pipeline():
    client = create_client()

    planner = Agent(
        name="planner",
        instructions="You create detailed plans for the given task.",
        chat_client=client,
    )
    executor = Agent(
        name="executor",
        instructions="You execute the plan provided. Output the results.",
        chat_client=client,
    )

    return SequentialBuilder().add_agent(planner).add_agent(executor).build()
```

### Handoff Example

```python
from __future__ import annotations

from agent_framework import Agent
from agent_framework_orchestrations import HandoffBuilder
from taskflow.config import create_client


def create_handoff():
    client = create_client()

    router = Agent(name="router", instructions="Route to the correct specialist.", chat_client=client)
    specialist_a = Agent(name="specialist-a", instructions="Handle type A requests.", chat_client=client)
    specialist_b = Agent(name="specialist-b", instructions="Handle type B requests.", chat_client=client)

    return (
        HandoffBuilder()
        .set_triage_agent(router)
        .add_agent(specialist_a, condition="type A requests")
        .add_agent(specialist_b, condition="type B requests")
        .build()
    )
```

4. Export from `src/taskflow/orchestrations/__init__.py`.

5. Create a test in `tests/test_phase_06/`.

6. Create a runnable example in `examples/` if this is the first orchestration.
