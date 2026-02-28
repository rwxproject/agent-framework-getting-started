---
name: add-middleware
description: Generate agent, chat, or function middleware
---

# /add-middleware

Generate a new middleware class for the TaskFlow agent. Ask the user which level and purpose.

## Middleware Levels

- **AgentMiddleware** — wraps the entire agent run (before/after)
- **ChatMiddleware** — wraps LLM API calls (before/after)
- **FunctionMiddleware** — wraps tool executions (before/after)

## Steps

1. Ask the user for:
   - Middleware level (agent, chat, or function)
   - Purpose (logging, timing, auth, rate limiting, etc.)
   - Any configuration the middleware needs

2. Generate the middleware in `src/taskflow/middleware/`:

### AgentMiddleware Template

```python
from __future__ import annotations

from agent_framework import AgentMiddleware


class <Name>AgentMiddleware(AgentMiddleware):
    """<Description>."""

    async def on_agent_start(self, context):
        """Called before the agent processes a message."""
        ...

    async def on_agent_end(self, context, result):
        """Called after the agent produces a result."""
        ...
```

### ChatMiddleware Template

```python
from __future__ import annotations

from agent_framework import ChatMiddleware


class <Name>ChatMiddleware(ChatMiddleware):
    """<Description>."""

    async def on_chat_start(self, context, messages):
        """Called before sending messages to the LLM."""
        ...

    async def on_chat_end(self, context, response):
        """Called after receiving the LLM response."""
        ...
```

### FunctionMiddleware Template

```python
from __future__ import annotations

from agent_framework import FunctionMiddleware


class <Name>FunctionMiddleware(FunctionMiddleware):
    """<Description>."""

    async def on_function_start(self, context, function_call):
        """Called before executing a tool."""
        ...

    async def on_function_end(self, context, function_call, result):
        """Called after a tool returns."""
        ...
```

3. Export from `src/taskflow/middleware/__init__.py`.

4. Create a test in `tests/test_phase_03/`:

```python
from __future__ import annotations

import pytest
from taskflow.middleware.<module> import <ClassName>


@pytest.mark.asyncio
async def test_<middleware_name>():
    middleware = <ClassName>()
    # Test middleware behavior
    ...
```

5. Show the user how to attach the middleware to an agent:

```python
agent = Agent(
    name="my-agent",
    instructions="...",
    chat_client=client,
    middleware=[<ClassName>()],
)
```
