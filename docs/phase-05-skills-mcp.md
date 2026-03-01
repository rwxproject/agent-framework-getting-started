# Phase 5 — Skills & MCP Integration

Skills provide reusable domain knowledge, while MCP (Model Context Protocol)
connects agents to external tool servers.

## SKILL.md Format

Skills are defined as Markdown files with YAML frontmatter:

```markdown
---
name: task-management
description: Task management best practices
version: "1.0"
---

# Task Management Skill

## Overview
(Domain knowledge and patterns the agent should follow)
```

Place skills in a directory structure:

```
skills/
  task-management/
    SKILL.md
    references/
      prioritisation-guide.md
```

## FileAgentSkillsProvider

Load skills into an agent with `FileAgentSkillsProvider`:

```python
from agent_framework import Agent, FileAgentSkillsProvider

skills_provider = FileAgentSkillsProvider(
    skill_paths=["path/to/skills/task-management"],
)

agent = Agent(
    client=client,
    name="skilled-agent",
    instructions="...",
    context_providers=[skills_provider],
)
```

The provider reads SKILL.md files and injects their content as context,
giving the agent domain expertise without hard-coding it in instructions.

## MCP Client Patterns

### Stdio Servers

Stdio MCP servers run as subprocesses:

```python
from agent_framework import MCPStdioTool

fetch_tool = MCPStdioTool(
    name="fetch",
    command="uvx",
    args=["mcp-server-fetch"],
)

agent = Agent(client=client, tools=[fetch_tool], ...)
```

### HTTP Servers

Streamable HTTP MCP servers connect over the network:

```python
from agent_framework import MCPStreamableHTTPTool

api_tool = MCPStreamableHTTPTool(
    name="my-api",
    url="http://localhost:8080/mcp",
)
```

### MCPManager

Use the `MCPManager` to load MCP servers from configuration:

```python
from taskflow.mcp import MCPManager

manager = MCPManager()           # reads taskflow.config.yaml
tools = manager.get_tools()      # list of MCP tools
agent = Agent(client=client, tools=tools, ...)
```

Or add servers programmatically:

```python
manager = MCPManager(servers={})
manager.add_stdio("fetch", "uvx", ["mcp-server-fetch"])
manager.add_http("api", "http://localhost:8080/mcp")
```

## MCP Server Patterns

Expose an agent as an MCP server so other tools can call it:

```python
# Conceptual — wrap agent tools for MCP serving
from agent_framework import MCPServerAdapter

server = MCPServerAdapter(agent=agent)
server.serve_stdio()   # or server.serve_http(port=8080)
```

## Configuration

Define MCP servers in `taskflow.config.yaml`:

```yaml
mcp_servers:
  fetch:
    type: stdio
    command: uvx
    args: [mcp-server-fetch]

  my-api:
    type: http
    url: http://localhost:8080/mcp
```

## Best Practices

1. **Skills for knowledge, MCP for actions** — skills inject domain
   expertise; MCP provides external tool access.
2. **Version your skills** — use frontmatter versioning to track changes.
3. **Keep skills focused** — one skill per domain area.
4. **Prefer config-driven MCP** — define servers in YAML, not code.
5. **Handle MCP failures gracefully** — MCP servers may be unavailable;
   the agent should degrade gracefully.

## Remote MCP Skills

Connect to a remote MCP server to discover both tools *and* skill resources
using `MCPSkillsClient`:

```python
from taskflow.mcp import MCPSkillsClient
from taskflow.middleware import MCPSkillsChatMiddleware

# 1. Discover tools + skills from remote server
client = MCPSkillsClient("http://localhost:8000/mcp")
result = await client.discover()
# result.tools  -> [MCPStreamableHTTPTool(...)]
# result.skills -> {"task-management": "# Task Management...", ...}

# 2. Create agent with MCP tools + skill context
agent = llm_client.as_agent(
    name="task-agent",
    tools=result.tools,
    middleware=[MCPSkillsChatMiddleware(result.skills)],
)
```

### Architecture

```
MCP Server (FastMCP)          Agent Framework
┌─────────────────┐           ┌──────────────────────────────┐
│ tools/           │◄─────────│ MCPStreamableHTTPTool        │
│   create_task    │  tools   │   (auto-discovers tools)     │
│   list_tasks     │          │                              │
│   search_tasks   │          │ MCPSkillsClient              │
│   get_task_stats │          │   .discover() ─► tools +     │
│                  │          │                  skills       │
│ skills/          │◄─────────│                              │
│   task-mgmt/     │ resources│ MCPSkillsChatMiddleware      │
│   code-review/   │          │   (injects skill content     │
└─────────────────┘           │    as system messages)       │
                              └──────────────────────────────┘
```

### MCPSkillsClient

Bridges two client types:
- `MCPStreamableHTTPTool` discovers tools but not resources.
- `fastmcp.Client` discovers resources but returns raw content.

`MCPSkillsClient.discover()` combines both into a single
`MCPDiscoveryResult`:

```python
@dataclass
class MCPDiscoveryResult:
    tools: list[MCPStreamableHTTPTool]
    skills: dict[str, str]  # skill_name -> markdown content
```

### MCPSkillsChatMiddleware

Injects skill content as system messages using the same pattern as
`StaticContentMiddleware`:

```python
middleware = MCPSkillsChatMiddleware(result.skills)
# Inserts after first system message, labelled [MCP-SKILL]
```
