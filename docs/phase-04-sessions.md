# Phase 4 — Sessions & Memory

Agents become truly useful when they remember context across turns. Phase 4
introduces **sessions**, **context providers**, and **state management**.

## Sessions and Multi-Turn Conversations

A session wraps conversation history so the agent can reference earlier turns:

```python
from agent_framework import Agent

agent = Agent(client=client, name="assistant", instructions="...")
session = agent.create_session()

# Each call shares the same history
await agent.run("First message", session=session)
await agent.run("Follow-up message", session=session)
```

## BaseContextProvider

Context providers hook into the agent lifecycle to inject dynamic instructions
or tools **before** each run and extract information **after** each run.

```python
from agent_framework import BaseContextProvider, SessionContext

class MyProvider(BaseContextProvider):
    source_id: str = "my_provider"

    async def before_run(self, *, agent, session, context, state):
        context.extend_instructions(self.source_id, "Extra instructions here")

    async def after_run(self, *, agent, session, context, state):
        state["key"] = "extracted value"
```

Key methods on `SessionContext`:

| Method | Purpose |
|---|---|
| `context.extend_instructions(source_id, text)` | Add instructions for this turn |
| `context.extend_tools(source_id, tools)` | Add tools for this turn |

The `state` dict is scoped per provider (keyed by `source_id`) and persists
across turns within the session.

## BaseHistoryProvider and InMemoryHistoryProvider

By default, sessions use `InMemoryHistoryProvider` which keeps messages in
memory. For production use, implement `BaseHistoryProvider` to persist
messages to a database or file system.

## State Management

Session state is a dictionary accessible via `session.state`:

```python
session.state["my_key"] = {"count": 42}
```

For typed state, use `register_state_type`:

```python
from agent_framework import register_state_type
from dataclasses import dataclass

@dataclass
class Metrics:
    turn_count: int = 0

register_state_type(Metrics)  # key defaults to "metrics" (cls.__name__.lower())
session.state["metrics"] = Metrics(turn_count=5)
```

## Included Providers

| Provider | Purpose |
|---|---|
| `UserPreferencesProvider` | Tracks user preferences (e.g., "brief responses") |
| `TaskContextProvider` | Injects current task list as context |
| `ProjectMemoryProvider` | Long-term project notes and decisions |

## Best Practices

1. **Keep state small** — store summaries, not full transcripts.
2. **Use `source_id`** consistently — it keys both instructions and state.
3. **Prefer `after_run`** for extraction — the full conversation is available.
4. **Cap state growth** — set max entries to prevent unbounded memory.
5. **Seed state externally** — load data from your database into
   `session.state` before the first `agent.run()` call.
