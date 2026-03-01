# Agent Framework Getting Started

Progressive 10-phase project teaching the Microsoft Agent Framework through TaskFlow, an AI-powered task management system.

## Phases

1. **Hello Agent** — Agent, BaseChatClient, simple instructions
2. **Tools** — @tool decorator, type hints, Pydantic models
3. **Middleware** — Agent/Chat/Function middleware pipeline
4. **Sessions** — AgentSession, memory, context providers
5. **Skills & MCP** — Skill registration, MCP tool integration
6. **Orchestrations** — Sequential, Concurrent, Handoff, GroupChat, Magentic
7. **Workflows** — Executor, WorkflowBuilder, edges, checkpointing, HITL
8. **Dynamic Agents** — Declarative YAML agents, discovery, MCP servers
9. **A2A Protocol** — Agent-to-Agent interop with A2AAgent
10. **Production** — OpenTelemetry, DevUI, error handling, deployment

## Project Layout

```
src/taskflow/           # Main package
  config.py             # create_client(), get_config() — provider factory
  models.py             # Pydantic models (Task, Project, etc.)
  agents/               # Agent definitions
  tools/                # @tool functions
  middleware/            # Middleware classes
  providers/             # Context providers
  orchestrations/       # Multi-agent patterns
  workflows/            # Workflow executors and builders
  mcp/                  # MCP client/server
  a2a/                  # A2A endpoints
  declarative/          # YAML-based agent definitions
  discovery/            # Agent/skill discovery
  hosting/              # Server hosting
  observability/        # OpenTelemetry instrumentation
tests/
  test_phase_01/ .. test_phase_10/
examples/               # Standalone runnable examples
```

## Framework API Quick Reference

### Imports

```python
from __future__ import annotations

# Core
from agent_framework import Agent, tool, AgentSession, BaseChatClient, SecretString

# Azure providers
from agent_framework.azure import AzureOpenAIResponsesClient, AzureOpenAIChatClient

# OpenAI provider
from agent_framework.openai import OpenAIChatClient

# Ollama provider
from agent_framework_ollama import OllamaChatClient

# Anthropic provider
from agent_framework_anthropic import AnthropicClient

# Orchestrations
from agent_framework_orchestrations import (
    SequentialBuilder,
    ConcurrentBuilder,
    HandoffBuilder,
    GroupChatBuilder,
    MagenticBuilder,
)

# A2A
from agent_framework_a2a import A2AAgent

# Declarative
from agent_framework_declarative import DeclarativeAgent

# MCP tools
from agent_framework import MCPStdioTool, MCPStreamableHTTPTool
```

### Config System

```python
from taskflow.config import create_client, get_config

client = create_client()            # default provider from taskflow.config.yaml
client = create_client("ollama")    # explicit provider
```

Authentication uses API keys from `.env` (set `AZURE_AI_API_KEY`, `OPENAI_API_KEY`, etc.).
Falls back to `AzureCliCredential` for Azure providers if no API key is set.

### Agent Pattern

```python
client = create_client()
agent = client.as_agent(
    name="my-agent",
    instructions="You are a helpful assistant.",
    tools=[my_tool],
)
response = await agent.run("Hello!")
print(response.text)
```

### Tool Pattern

```python
from typing import Annotated
from pydantic import Field

@tool
def get_task(
    task_id: Annotated[str, Field(description="The task ID to retrieve")],
) -> str:
    """Retrieve a task by ID."""
    return f"Task {task_id}: ..."
```

### Middleware Pattern

```python
from agent_framework import AgentMiddleware, AgentContext

class LoggingMiddleware(AgentMiddleware):
    async def process(self, context: AgentContext, call_next) -> None:
        print(f"Agent {context.agent.name} starting")
        await call_next()
        print(f"Agent {context.agent.name} finished")
```

### Session Pattern

```python
session = agent.create_session()
response = await agent.run("Create a task", session=session)
response = await agent.run("What did I just create?", session=session)  # remembers
```

## Coding Conventions

- Always use `from __future__ import annotations` at the top of every module
- Use async/await for all agent and tool functions
- Type-hint all function signatures
- Use Pydantic models for structured data
- Use `create_client()` from `taskflow.config` instead of constructing clients directly
- Run tests with `uv run pytest`
- Format with `uv run ruff format .` and lint with `uv run ruff check .`
