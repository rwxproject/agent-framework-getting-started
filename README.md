# Agent Framework Getting Started

A progressive 10-phase tutorial that teaches the [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) through **TaskFlow** — an AI-powered task management system built from scratch.

Each phase introduces a new framework concept, with interactive Jupyter notebooks, standalone Python examples, documentation, and tests.

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager

### Install

```bash
git clone <repo-url>
cd agent-framework-getting-started

uv venv --python 3.13
source .venv/bin/activate
uv sync --all-extras --all-groups
```

### Configure

1. Copy the example files:

```bash
cp .env.example .env
cp taskflow.config.yaml.example taskflow.config.yaml
```

2. Edit `.env` with your provider credentials. At minimum, configure one of:

| Provider | Required Env Vars |
|---|---|
| Azure OpenAI | `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT_NAME` |
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Ollama (local) | `OLLAMA_HOST`, `OLLAMA_MODEL` |

3. Edit `taskflow.config.yaml` — set `default_provider` to match your configured provider.

### Run Your First Notebook

```bash
uv run jupyter lab examples/01_hello_agent/phase_01_hello_agent.ipynb
```

Or execute it non-interactively:

```bash
uv run jupyter execute examples/01_hello_agent/phase_01_hello_agent.ipynb
```

## Phases

| Phase | Topic | Notebook | Docs |
|:---:|---|---|---|
| 1 | **Hello Agent** — Agent, BaseChatClient, instructions | [notebook](examples/01_hello_agent/phase_01_hello_agent.ipynb) | [docs](docs/phase-01-hello-agent.md) |
| 2 | **Tools** — `@tool` decorator, type hints, Pydantic models | [notebook](examples/02_tools/phase_02_tools.ipynb) | [docs](docs/phase-02-tools.md) |
| 3 | **Middleware** — Agent/Chat/Function middleware pipeline | [notebook](examples/03_middleware/phase_03_middleware.ipynb) | [docs](docs/phase-03-middleware.md) |
| 4 | **Sessions** — AgentSession, memory, context providers | [notebook](examples/04_sessions/phase_04_sessions.ipynb) | [docs](docs/phase-04-sessions.md) |
| 5 | **Skills & MCP** — Skill registration, MCP tool integration | [notebook](examples/05_skills_mcp/phase_05_skills_mcp.ipynb) | [docs](docs/phase-05-skills-mcp.md) |
| 6 | **Orchestrations** — Sequential, Concurrent, Handoff, GroupChat, Magentic | [notebook](examples/06_orchestrations/phase_06_orchestrations.ipynb) | [docs](docs/phase-06-orchestrations.md) |
| 7 | **Workflows** — Executor, WorkflowBuilder, edges, checkpointing, HITL | [notebook](examples/07_workflows/phase_07_workflows.ipynb) | [docs](docs/phase-07-workflows.md) |
| 8 | **Dynamic Agents** — Declarative YAML agents, discovery, MCP servers | [notebook](examples/08_dynamic_agents/phase_08_dynamic_agents.ipynb) | [docs](docs/phase-08-dynamic-agents.md) |
| 9 | **A2A Protocol** — Agent-to-Agent interop with A2AAgent | [notebook](examples/09_a2a_declarative/phase_09_a2a_declarative.ipynb) | [docs](docs/phase-09-a2a-declarative.md) |
| 10 | **Production** — OpenTelemetry, DevUI, error handling, deployment | [notebook](examples/10_production/phase_10_production.ipynb) | [docs](docs/phase-10-production.md) |

## Project Structure

```
src/taskflow/           # Main package
  config.py             # create_client() — provider factory
  models.py             # Pydantic models (Task, Project, etc.)
  agents/               # Agent definitions
  tools/                # @tool functions
  middleware/            # Middleware classes
  providers/            # Context providers
  orchestrations/       # Multi-agent orchestration patterns
  workflows/            # Workflow executors and builders
  mcp/                  # MCP client integration
  a2a/                  # A2A protocol endpoints
  declarative/          # YAML-based agent definitions
  discovery/            # Agent/skill discovery
  hosting/              # Server hosting (DevUI)
  observability/        # OpenTelemetry instrumentation
examples/               # Standalone runnable examples per phase
docs/                   # Phase documentation
tests/                  # Tests organized by phase
  test_phase_01/ .. test_phase_10/
```

## Configuration

### Supported Providers

| Provider | Config Key | Package |
|---|---|---|
| Azure OpenAI (Responses API) | `azure_foundry` | `agent-framework-azure-ai` |
| Azure OpenAI (Chat Completions) | `azure_openai` | `agent-framework-azure-ai` |
| OpenAI | `openai` | `agent-framework-core` |
| Anthropic | `anthropic` | `agent-framework-anthropic` |
| Ollama | `ollama` | `agent-framework-ollama` |
| LiteLLM | `litellm` | (OpenAI-compatible) |

All providers are used through the same factory:

```python
from taskflow.config import create_client

client = create_client()            # uses default_provider from config
client = create_client("ollama")    # explicit provider
```

### Installing Provider Extras

```bash
uv sync --extra azure          # Azure OpenAI
uv sync --extra ollama         # Ollama
uv sync --extra anthropic      # Anthropic
uv sync --all-extras           # Everything
```

## Running Tests

```bash
uv run pytest
```

All 165 tests run without any LLM API calls — they use mocks and test the framework integration directly.

## Running Notebooks

Interactive:

```bash
uv run jupyter lab
```

Non-interactive (all 10 phases — requires a configured LLM provider):

```bash
uv run jupyter execute examples/01_hello_agent/phase_01_hello_agent.ipynb
```

## MCP Server

The companion [mcp-framework-getting-started](../mcp-framework-getting-started) repo provides a FastMCP server with task management tools and skill resources. It demonstrates Phase 5 and Phase 8 MCP integration patterns.

Start the server:

```bash
cd ../mcp-framework-getting-started
uv run python server.py
# Server runs on http://localhost:8000/mcp
```

Then connect from this project using `MCPStreamableHTTPTool` or `MCPSkillsClient`.

## Claude Code Integration

This project includes a `.claude/` directory with commands, skills, and agents for use with [Claude Code](https://claude.com/claude-code):

- **Commands** — `/add-tool`, `/add-middleware`, `/add-workflow`, `/scaffold-project`, `/next-phase`, and more
- **Skills** — Getting started, MCP integration, orchestration patterns, workflow design
- **Agents** — Guide (teaching), Scaffold (project setup), Generate (code generation)
