---
name: getting-started
description: Core framework concepts — Agent, BaseChatClient, tools, sessions
version: "1.0"
---

# Getting Started with Agent Framework

## Overview

The Microsoft Agent Framework provides a layered architecture for building AI agents. The core building blocks are the Agent (orchestration logic), BaseChatClient (LLM communication), and tools (capabilities the agent can invoke).

## Key Concepts

### Agent

The `Agent` class is the central abstraction. It wraps a chat client with instructions (system prompt), optional tools, and middleware.

```python
from agent_framework import Agent
from taskflow.config import create_client

client = create_client()
agent = Agent(
    client=client,
    name="task-agent",
    instructions="You manage tasks. Use the provided tools to create, update, and query tasks.",
    tools=[create_task, list_tasks, update_task],
)
```

### BaseChatClient

All LLM providers implement `BaseChatClient`. Use `create_client()` from `taskflow.config` to create the right client based on configuration.

Provider options: `azure_foundry`, `azure_openai`, `openai`, `ollama`, `litellm`.

### Running an Agent

```python
result = await agent.run("Create a high-priority task for code review")
print(result)  # prints the agent's text response
```

The `run()` method returns an `AgentResponse`. Print it directly or access `.text` for the response string.

### Tools

Tools are async Python functions decorated with `@tool`. The framework extracts type information and the docstring to build a schema the LLM uses to decide when and how to call the tool.

```python
from agent_framework import tool

@tool
async def create_task(title: str, priority: str = "medium") -> str:
    """Create a new task with the given title and priority.

    Args:
        title: Short description of the task.
        priority: One of low, medium, high, critical.
    """
    task = Task(id=uuid4().hex[:8], title=title, priority=TaskPriority(priority))
    store[task.id] = task
    return f"Created task {task.id}: {title}"
```

### AgentSession

`AgentSession` adds conversational memory to an agent, allowing multi-turn interactions.

```python
session = agent.create_session()
r1 = await agent.run("Create a task for code review", session=session)
r2 = await agent.run("Set it to high priority", session=session)  # remembers context from r1
```

## Patterns

- One agent per domain responsibility (task management, calendar, reporting)
- Tools should be focused — one action per tool
- Use `create_client()` to stay provider-agnostic
- Always run agents with `await` (everything is async)

## Common Pitfalls

- Forgetting `from __future__ import annotations` — causes runtime type errors
- Missing `await` on `agent.run()` — returns a coroutine, not a result
- Vague tool docstrings — the LLM cannot figure out when to call poorly described tools
- Constructing clients directly instead of using `create_client()` — breaks provider switching
- Synchronous tool functions — must be `async def` when used with the agent
