# Phase 3: Middleware

Intercept, observe, and modify agent and tool execution with middleware.

## Core Concepts

### Three Middleware Layers

The framework provides three distinct middleware layers:

| Layer | Context Type | Intercepts |
|-------|-------------|------------|
| **Agent** | `AgentContext` | The entire agent `run()` call |
| **Chat** | `ChatContext` | Each LLM API request |
| **Function** | `FunctionInvocationContext` | Each tool invocation |

### The `call_next` Pattern

All middleware follows the same pattern:

```python
async def process(self, context, call_next):
    # Before: inspect/modify the request
    print(f"Before: {context.agent.name}")

    await call_next()  # Execute the next middleware or final operation

    # After: inspect/modify the result
    print(f"After: {context.result}")
```

- Code **before** `call_next()` runs before the operation
- Code **after** `call_next()` runs after the operation completes
- The `context.result` is populated after `call_next()` returns

### Middleware Ordering

Middleware executes in the order registered. The first middleware in the list
wraps around all subsequent middleware:

```
[Middleware A] -> [Middleware B] -> [Middleware C] -> [Agent/Tool]
```

Execution flow:
1. A.before -> B.before -> C.before -> execute -> C.after -> B.after -> A.after

## Class-based vs Function-based

### Class-based (subclass `AgentMiddleware` / `FunctionMiddleware`)

```python
from agent_framework import AgentMiddleware, AgentContext

class LoggingMiddleware(AgentMiddleware):
    async def process(self, context: AgentContext, call_next):
        print(f"Agent: {context.agent.name}")
        await call_next()
        print(f"Result: {context.result.text}")
```

Use class-based middleware when you need:
- Constructor parameters (configuration)
- Instance state (e.g., timing data, counters)
- Complex logic

### Function-based (decorated with `@agent_middleware` / `@function_middleware`)

```python
from agent_framework import function_middleware, FunctionInvocationContext

@function_middleware
async def log_tools(context: FunctionInvocationContext, call_next):
    print(f"Calling: {context.function.name}")
    await call_next()
    print(f"Result: {context.result}")
```

Use function-based middleware for simple, stateless interceptors.

## MiddlewareTermination

Raise `MiddlewareTermination` to short-circuit execution without calling
the downstream middleware or the agent/tool:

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

## Best Practices

- **Keep middleware focused**: Each middleware should have a single responsibility
- **Always call `call_next()`** unless you intentionally want to short-circuit
- **Use `context.metadata`** to pass data between middleware in the chain
- **Order matters**: Put error handlers outermost so they catch all exceptions
- **Prefer function middleware for tools**: It avoids class boilerplate for simple logging

## Exercises

1. Write a middleware that counts the total number of tokens used
2. Create a caching middleware that stores and replays identical queries
3. Build a rate-limiting middleware using `MiddlewareTermination`
4. Write a function middleware that validates tool arguments before execution
