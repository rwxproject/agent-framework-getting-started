# Phase 9: A2A Protocol & Declarative Agents

This phase covers two complementary patterns: the Agent-to-Agent (A2A) protocol for inter-agent communication, and declarative YAML-based agent/workflow definitions.

## A2A Protocol Overview

The A2A protocol enables agents to communicate across processes, languages, and networks. It provides:

- **Agent cards** — machine-readable capability descriptions
- **Task endpoints** — submit work to remote agents
- **Streaming** — real-time responses for long-running tasks
- **Discovery** — find agents and their capabilities

## A2A Server

Expose an agent via the A2A protocol:

```python
from taskflow.a2a.server import create_a2a_server

server = create_a2a_server(
    agent=my_agent,
    host="0.0.0.0",
    port=5000,
    name="Task Manager",
    description="Manages tasks via A2A protocol",
    skills=["task-creation", "task-listing"],
)
await server.start()
```

The server provides:
- `/.well-known/agent.json` — agent card for discovery
- Task submission and response endpoints
- Streaming support

## Agent Cards

Agent cards describe what an agent can do:

```python
from taskflow.a2a.server import AgentCard

card = AgentCard(
    name="Task Manager",
    description="Manages tasks and projects",
    skills=["task-creation", "task-listing"],
    endpoint="http://localhost:5000",
    version="1.0.0",
)
```

## A2A Client

Connect to and communicate with A2A agents:

```python
from taskflow.a2a.client import A2AClient

client = A2AClient()
await client.connect("http://localhost:5000")

card = await client.get_agent_card()
response = await client.send_task("Create a new project plan")
print(response.result)

await client.disconnect()
```

## Declarative Agent YAML

Define agents in YAML instead of Python:

```yaml
# task_agent.yaml
name: task-agent
type: agent
client:
  provider: azure_foundry
instructions: |
  You are a task management assistant...
tools:
  - taskflow.tools.task_tools.create_task
  - taskflow.tools.task_tools.list_tasks
settings:
  max_turns: 10
```

Load and create:

```python
import yaml
from agent_framework import Agent

with open("task_agent.yaml") as f:
    config = yaml.safe_load(f)

agent = Agent(
    client=create_client(config["client"]["provider"]),
    name=config["name"],
    instructions=config["instructions"],
)
```

## Declarative Workflow YAML

Define workflows in YAML:

```yaml
# task_pipeline.yaml
name: task-pipeline
type: workflow
start: classifier
executors:
  classifier:
    type: function
    id: classifier
  processor:
    type: function
    id: processor
edges:
  - from: classifier
    to: processor
```

## Best Practices

1. **Use A2A for cross-process communication** between independently deployed agents
2. **Use agent cards** to describe capabilities for discovery
3. **Prefer declarative YAML** for agents that change configuration frequently
4. **Keep YAML simple** — complex logic belongs in Python code
5. **Version your YAML definitions** alongside your code

## Examples

| Example | Pattern | File |
|---------|---------|------|
| A2A server | Expose agent | `examples/09_a2a_declarative/a2a_server.py` |
| A2A client | Connect & send | `examples/09_a2a_declarative/a2a_client.py` |
| Declarative agent | YAML agent | `examples/09_a2a_declarative/declarative_agent.py` |
| Declarative workflow | YAML pipeline | `examples/09_a2a_declarative/declarative_workflow.py` |
