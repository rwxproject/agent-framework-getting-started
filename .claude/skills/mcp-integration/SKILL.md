---
name: mcp-integration
description: MCP client and server patterns for external tool integration
version: "1.0"
---

# MCP Integration

## Overview

Model Context Protocol (MCP) enables agents to use tools hosted in external processes. The framework supports two transport mechanisms: stdio (local processes) and Streamable HTTP (remote servers). MCP tools are registered with agents just like native `@tool` functions.

## Key Concepts

### MCP Transports

- **Stdio** (`MCPStdioTool`) — launches a local subprocess and communicates via stdin/stdout. Ideal for local tools, CLI wrappers, and development.
- **Streamable HTTP** (`MCPStreamableHTTPTool`) — connects to an HTTP endpoint. Ideal for shared/remote tool servers.

### MCPStdioTool

```python
from agent_framework import MCPStdioTool

filesystem_tool = MCPStdioTool(
    command="uvx",
    args=["mcp-server-filesystem", "/path/to/allowed/dir"],
)

agent = Agent(
    name="file-agent",
    instructions="You can read and write files.",
    chat_client=client,
    tools=[filesystem_tool],
)
```

The agent discovers available tools from the MCP server at runtime. Each tool exposed by the server becomes available to the LLM.

### MCPStreamableHTTPTool

```python
from agent_framework import MCPStreamableHTTPTool

remote_tool = MCPStreamableHTTPTool(
    url="http://localhost:8080/mcp",
)

agent = Agent(
    name="remote-agent",
    instructions="You can use remote tools.",
    chat_client=client,
    tools=[remote_tool],
)
```

### Hosting an MCP Server

You can expose your own tools as an MCP server that other agents (or other frameworks) can consume.

```python
from agent_framework import tool, MCPServer

@tool
async def search_tasks(query: str) -> str:
    """Search tasks by keyword."""
    ...

server = MCPServer(name="taskflow-mcp", tools=[search_tasks])
server.run_stdio()  # or server.run_http(port=8080)
```

### Config-Driven MCP

Register MCP servers in `taskflow.config.yaml`:

```yaml
mcp_servers:
  filesystem:
    type: stdio
    command: uvx
    args: [mcp-server-filesystem, ./data]
  remote-tools:
    type: http
    url: http://localhost:8080/mcp
```

## Patterns

- Use stdio for development and local tools
- Use Streamable HTTP for shared team tools and production services
- Register MCP servers in config for declarative setup
- Combine native `@tool` functions with MCP tools on the same agent
- Use MCP servers to expose agent capabilities to non-Python clients

## Examples

### Using a Database MCP Server

```python
db_tool = MCPStdioTool(
    command="uvx",
    args=["mcp-server-sqlite", "--db-path", "tasks.db"],
)

agent = Agent(
    name="db-agent",
    instructions="You can query the task database using SQL.",
    chat_client=client,
    tools=[db_tool],
)
```

### Combining Native and MCP Tools

```python
agent = Agent(
    name="hybrid-agent",
    instructions="You manage tasks and can access the filesystem.",
    chat_client=client,
    tools=[create_task, list_tasks, filesystem_mcp_tool],
)
```

## Remote MCP Skills

Connect to a remote MCP server to discover both tools *and* skill resources:

```python
from taskflow.mcp import MCPSkillsClient
from taskflow.middleware import MCPSkillsChatMiddleware

# 1. Discover tools + skills from remote server
mcp_client = MCPSkillsClient("http://localhost:8000/mcp")
result = await mcp_client.discover()
# result.tools  -> [MCPStreamableHTTPTool(...)]
# result.skills -> {"task-management": "# Task Management...", ...}

# 2. Create agent with MCP tools + skill context
agent = Agent(
    client=llm_client,
    name="task-agent",
    tools=result.tools,
    middleware=[MCPSkillsChatMiddleware(result.skills)],
)
```

`MCPSkillsClient.discover()` bridges two client types:
- `MCPStreamableHTTPTool` discovers tools but not resources
- `fastmcp.Client` discovers resources but returns raw content

`MCPSkillsChatMiddleware` injects skill content as system messages (labelled `[MCP-SKILL]`).

## Common Pitfalls

- MCP server process not found — ensure the command is installed and on PATH (use `uvx` for Python packages)
- Stdio server hanging — check that the server writes to stdout and reads from stdin correctly
- HTTP connection refused — verify the server URL and that the server is running
- Tool name collisions — MCP tool names must not conflict with native tool function names
- Forgetting to handle MCP server lifecycle — stdio servers are subprocesses that need cleanup
