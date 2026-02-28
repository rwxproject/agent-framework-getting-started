---
name: add-context-provider
description: Generate a BaseContextProvider subclass for dynamic context injection
---

# /add-context-provider

Generate a new context provider that injects dynamic context into agent prompts. Ask the user what context should be provided.

## Steps

1. Ask the user for:
   - Provider name
   - What context it provides (user preferences, system state, time-based info, etc.)
   - Data source (database, API, file, environment)

2. Generate the provider in `src/taskflow/providers/`:

```python
from __future__ import annotations

from agent_framework import BaseContextProvider


class <Name>ContextProvider(BaseContextProvider):
    """Provides <description> context to agents.

    This context is injected into the agent's system prompt for every turn.
    """

    def __init__(self, <config_params>):
        self.<param> = <param>

    async def get_context(self, session_id: str) -> str:
        """Return contextual information for the given session.

        Args:
            session_id: The current session identifier.
        """
        # Fetch relevant context
        ...
        return f"<Context information>"
```

3. Export from `src/taskflow/providers/__init__.py`.

4. Create a test in `tests/test_phase_04/`:

```python
from __future__ import annotations

import pytest
from taskflow.providers.<module> import <Name>ContextProvider


@pytest.mark.asyncio
async def test_<provider_name>_context():
    provider = <Name>ContextProvider(<test_config>)
    context = await provider.get_context("test-session")
    assert isinstance(context, str)
    assert len(context) > 0
```

5. Show the user how to attach the provider to a session:

```python
from agent_framework import AgentSession

session = AgentSession(
    agent=agent,
    session_id="user-42",
    context_providers=[<Name>ContextProvider(<config>)],
)
```

## Rules

- Context providers must return strings (the framework injects them into the prompt)
- Keep context concise — every token counts against the context window
- Use caching if the data source is slow (but invalidate appropriately)
- Context providers are called on every turn — keep them fast
