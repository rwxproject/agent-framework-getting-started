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

## Content Injection Patterns

`ChatMiddleware` intercepts each LLM API call and gives you direct access to
`context.messages` — the mutable list of messages. This makes it the ideal
layer for injecting context before the model sees the request.

### Static Content — load files from disk

```python
from taskflow.middleware import StaticContentMiddleware

agent = client.as_agent(
    name="policy-agent",
    instructions="You are a task management assistant.",
    middleware=[
        StaticContentMiddleware(
            "content/task_policy.md",
            "content/response_guidelines.md",
            label="[POLICY]",
        ),
    ],
)
```

- Files are read once (cached) by default; pass `cache=False` to re-read on every call.
- Missing files are logged as warnings and skipped.
- Content is injected as system messages after the agent's primary instructions.

### Dynamic Content — compute at runtime

```python
from taskflow.middleware import (
    DynamicContextMiddleware,
    timestamp_context,
    user_context,
)

def sprint_context(_ctx) -> str:
    return "Current sprint: Sprint 14\nGoal: Complete auth module"

agent = client.as_agent(
    name="sprint-agent",
    instructions="You are a task management assistant.",
    middleware=[
        timestamp_context(),
        user_context("alice", role="tech-lead"),
        DynamicContextMiddleware(sprint_context, label="[SPRINT]"),
    ],
)
```

- Provider callable receives `ChatContext` and returns a string (sync or async).
- Empty string from provider = no injection.
- `timestamp_context()` and `user_context()` are built-in convenience factories.

### Request Transformation — PII redaction

```python
from taskflow.middleware import SensitiveDataFilter

pii_filter = SensitiveDataFilter()

agent = client.as_agent(
    name="safe-agent",
    instructions="You are a helpful assistant.",
    middleware=[pii_filter],
)

# Emails, phone numbers, SSNs are redacted before reaching the LLM
response = await agent.run("My email is alice@example.com")
print(pii_filter.redaction_count)  # 1
```

- Only `role="user"` messages are scanned; system/assistant messages are untouched.
- Pass custom `patterns` dict to override the defaults (email, phone, SSN).
- Track total redactions via the `redaction_count` property.

### ChatMiddleware vs BaseContextProvider

| | ChatMiddleware | BaseContextProvider |
|---|---|---|
| Layer | Each LLM API call | `before_run()` / `after_run()` |
| Requires session? | No | Yes (`AgentSession`) |
| Access | `context.messages` (mutable) | `SessionContext.extend_instructions()` |
| Best for | Stateless injection, transforms | Session-stateful context (Phase 4) |

## Best Practices

- **Keep middleware focused**: Each middleware should have a single responsibility
- **Always call `call_next()`** unless you intentionally want to short-circuit
- **Use `context.metadata`** to pass data between middleware in the chain
- **Order matters**: Put error handlers outermost so they catch all exceptions
- **Prefer function middleware for tools**: It avoids class boilerplate for simple logging
- **Use ChatMiddleware for content injection**: Direct `context.messages` access without session overhead

## Exercises

1. Write a middleware that counts the total number of tokens used
2. Create a caching middleware that stores and replays identical queries
3. Build a rate-limiting middleware using `MiddlewareTermination`
4. Write a function middleware that validates tool arguments before execution
