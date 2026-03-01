---
name: add-middleware
description: Generate agent, chat, or function middleware
---

# /add-middleware

Generate a new middleware class for the TaskFlow agent. Ask the user which level and purpose.

## Middleware Levels

- **AgentMiddleware** — wraps the entire agent `run()` call
- **ChatMiddleware** — wraps each LLM API request (ideal for content injection)
- **FunctionMiddleware** — wraps each tool invocation

## Steps

1. Ask the user for:
   - Middleware level (agent, chat, or function)
   - Purpose (logging, timing, auth, rate limiting, content injection, PII redaction, etc.)
   - Any configuration the middleware needs

2. Generate the middleware in `src/taskflow/middleware/`:

### AgentMiddleware Template

```python
from __future__ import annotations

from agent_framework import AgentMiddleware, AgentContext


class <Name>Middleware(AgentMiddleware):
    """<Description>."""

    async def process(self, context: AgentContext, call_next) -> None:
        # Before: inspect/modify the request
        print(f"Agent {context.agent.name} starting")

        await call_next()  # Execute the next middleware or agent

        # After: inspect/modify the result
        print(f"Agent {context.agent.name} finished: {context.result}")
```

### ChatMiddleware Template

```python
from __future__ import annotations

from agent_framework import ChatMiddleware, ChatContext, Content, Message


class <Name>ChatMiddleware(ChatMiddleware):
    """<Description>."""

    async def process(self, context: ChatContext, call_next) -> None:
        # Before: inject content into context.messages
        context.messages.insert(1, Message(
            role="system",
            contents=[Content.from_text(text="Injected context here")],
        ))

        await call_next()

        # After: inspect the LLM response
```

### FunctionMiddleware Template (class-based)

```python
from __future__ import annotations

from agent_framework import FunctionMiddleware, FunctionInvocationContext


class <Name>FunctionMiddleware(FunctionMiddleware):
    """<Description>."""

    async def process(self, context: FunctionInvocationContext, call_next) -> None:
        print(f"Calling tool: {context.function.name}")
        await call_next()
        print(f"Tool result: {context.result}")
```

### FunctionMiddleware Template (function-based)

```python
from agent_framework import function_middleware, FunctionInvocationContext


@function_middleware
async def log_tools(context: FunctionInvocationContext, call_next):
    print(f"Calling: {context.function.name}")
    await call_next()
    print(f"Result: {context.result}")
```

### MCP Skills ChatMiddleware

For injecting skill content from a remote MCP server:

```python
from taskflow.middleware import MCPSkillsChatMiddleware
from taskflow.mcp import MCPSkillsClient

# Discover tools + skills from remote MCP server
mcp_client = MCPSkillsClient("http://localhost:8000/mcp")
result = await mcp_client.discover()

# Create middleware that injects skill content as system messages
middleware = MCPSkillsChatMiddleware(result.skills)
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
    client=client,
    name="my-agent",
    instructions="...",
    middleware=[<ClassName>()],
)
```

### Short-Circuit with MiddlewareTermination

To stop execution without calling downstream middleware:

```python
from agent_framework import MiddlewareTermination, AgentResponse, Message, Content

class RateLimitMiddleware(AgentMiddleware):
    async def process(self, context, call_next):
        if self.is_rate_limited():
            context.result = AgentResponse(
                messages=[Message(role="assistant",
                    contents=[Content.from_text(text="Rate limit exceeded.")])]
            )
            raise MiddlewareTermination("Rate limited")
        await call_next()
```
