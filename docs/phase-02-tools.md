# Phase 2: Tools

Give your agent the ability to take action with function tools.

## Core Concepts

### The `@tool` Decorator

The `@tool` decorator transforms a regular Python function into a `FunctionTool`
that the agent can call:

```python
from agent_framework import tool

@tool
def create_task(title: str, priority: str = "medium") -> str:
    """Create a new task."""
    return f"Task created: {title}"
```

The decorator:
1. Generates a JSON schema from the function signature
2. Extracts the description from the docstring
3. Wraps the function for automatic parameter validation

### Parameter Descriptions with `Annotated`

Use `Annotated` with `Field` to provide rich parameter descriptions:

```python
from typing import Annotated
from pydantic import Field

@tool
def create_task(
    title: Annotated[str, Field(description="Short title for the task")],
    priority: Annotated[str, Field(description="Priority: low, medium, high")] = "medium",
) -> str:
    """Create a new task."""
    ...
```

You can also use a plain string annotation:

```python
@tool
def create_task(
    title: Annotated[str, "Short title for the task"],
) -> str:
    ...
```

### Registering Tools with an Agent

Pass tools as a list to `Agent()` or `client.as_agent()`:

```python
agent = client.as_agent(
    name="assistant",
    instructions="Use tools to manage tasks.",
    tools=[create_task, list_tasks, update_task, delete_task],
)
```

The agent will automatically decide when to call tools based on the
user's request and the tool descriptions.

## Approval Modes

Tools can require user approval before execution:

```python
@tool(approval_mode="always_require")
def delete_all_tasks() -> str:
    """Delete all tasks. This cannot be undone."""
    ...
```

| Mode | Behavior |
|------|----------|
| `"never_require"` | Tool runs automatically (default) |
| `"always_require"` | Agent emits a `user_input_request` for approval |

When approval is required, check `response.user_input_requests` for pending
approvals.

## Error Handling

When a tool raises an exception:

1. The framework catches the error
2. The error message is sent back to the model
3. The model can retry, use a different tool, or explain the failure

```python
@tool
def unreliable_search(query: str) -> str:
    """Search tasks."""
    raise ConnectionError("Database unavailable")
```

The agent will see the error and respond accordingly, often apologizing
and suggesting alternatives.

## Best Practices

- **Keep tools focused**: Each tool should do one thing well
- **Use descriptive names**: The model uses the function name to decide when to call it
- **Write clear docstrings**: The docstring becomes the tool description for the model
- **Annotate parameters**: Provide descriptions so the model knows what to pass
- **Return strings**: Tools should return human-readable string results
- **Handle errors gracefully**: Raise informative exceptions rather than returning error codes

## Exercises

1. Add a `search_tasks` tool that filters tasks by keyword
2. Create a tool with `approval_mode="always_require"` and handle the approval flow
3. Build a tool that calls an external API and handles timeouts
4. Combine task tools with calendar tools in a single agent
