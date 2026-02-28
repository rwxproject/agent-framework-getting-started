# Phase 8: Dynamic Agent Creation & Discovery

This phase covers patterns for creating agents at runtime based on discovered capabilities, rather than hardcoding agent configurations.

## Registry Pattern

The `AgentRegistry` stores MCP server configurations and creates agents on demand:

```python
from taskflow.discovery.agent_registry import AgentRegistry

registry = AgentRegistry()
registry.register("filesystem", {
    "transport": "stdio",
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-filesystem", "/tmp"],
    "description": "File system operations.",
})

# Lazily create an agent when needed
agent = registry.get_agent("filesystem", client)
```

Key features:
- Central configuration management
- Lazy agent creation (only when first requested)
- Agent caching (reuse across requests)
- Add/remove servers at runtime

## Discovery Pattern

The `AgentDiscoverer` connects to MCP servers at runtime to inspect capabilities:

```python
from taskflow.discovery.agent_discoverer import AgentDiscoverer

discoverer = AgentDiscoverer()
capabilities = await discoverer.discover_stdio("npx", ["-y", "server-name"])
agent = await discoverer.create_specialist(client, capabilities, task_description="...")
```

Discovers:
- **Tools** — functions the server can execute
- **Prompts** — pre-built prompt templates
- **Resources** — data the server can provide

## Skills Protocol (skills://)

A custom URI scheme for referencing MCP services:

```
skills://host:port/skill-name
```

```python
from taskflow.discovery.skills_protocol import SkillsProtocolHandler

handler = SkillsProtocolHandler()
host, port, skill = handler.parse_uri("skills://localhost:8080/code-review")
tool = await handler.resolve("skills://localhost:8080/code-review")
```

Use cases:
- Service catalogs and directories
- Configuration files referencing MCP services
- Dynamic routing between MCP endpoints

## MCP Inspector

Low-level inspection of MCP servers:

```python
from taskflow.discovery.mcp_inspector import MCPInspector

inspector = MCPInspector()
result = await inspector.inspect_stdio("npx", ["-y", "server-name"])
print(result.tool_names)
print(result.summary)
```

## Best Practices

1. **Prefer the Registry** for known services with stable configurations
2. **Use Discovery** for dynamic environments where services appear/disappear
3. **Use skills:// URIs** in configuration files for portable service references
4. **Cache agents** — creating agents is cheap but connecting to MCP servers is not
5. **Handle missing capabilities** gracefully when discovered tools change

## Examples

| Example | Pattern | File |
|---------|---------|------|
| Registry | Register and create | `examples/08_dynamic_agents/registry_pattern.py` |
| Discovery | Runtime inspection | `examples/08_dynamic_agents/discovery_pattern.py` |
| Skills protocol | URI-based discovery | `examples/08_dynamic_agents/skills_protocol.py` |
