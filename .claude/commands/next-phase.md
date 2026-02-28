---
name: next-phase
description: Guide to the next learning phase with objectives and checklist
---

# /next-phase

Determine the current phase and guide the user to the next one. Analyze the project to detect progress automatically.

## Phase Detection

Check the project for completed work:

- **Phase 1 done**: `src/taskflow/agents/` has at least one agent definition, `examples/` has a hello-agent script
- **Phase 2 done**: `src/taskflow/tools/` has `@tool` functions, tests exist in `test_phase_02/`
- **Phase 3 done**: `src/taskflow/middleware/` has middleware classes, tests in `test_phase_03/`
- **Phase 4 done**: Session or context provider usage exists, tests in `test_phase_04/`
- **Phase 5 done**: MCP integration or skill registration exists, tests in `test_phase_05/`
- **Phase 6 done**: Orchestration builder usage exists, tests in `test_phase_06/`
- **Phase 7 done**: Workflow with WorkflowBuilder exists, tests in `test_phase_07/`
- **Phase 8 done**: Declarative YAML agent or discovery exists, tests in `test_phase_08/`
- **Phase 9 done**: A2A endpoint exists, tests in `test_phase_09/`
- **Phase 10 done**: OpenTelemetry instrumentation exists, tests in `test_phase_10/`

## Phase Guides

### Phase 1: Hello Agent
**Objective**: Create and run your first agent.
- [ ] Configure a provider in `taskflow.config.yaml` and `.env`
- [ ] Create an agent in `src/taskflow/agents/hello.py`
- [ ] Run the agent from `examples/phase_01_hello.py`
- [ ] Verify the agent responds to a simple prompt
- [ ] Write a test in `tests/test_phase_01/`

### Phase 2: Tools
**Objective**: Give your agent capabilities with tools.
- [ ] Create task management tools (create, list, update, delete)
- [ ] Add tools to the agent
- [ ] Test that the agent calls tools correctly
- [ ] Add Pydantic models for structured tool I/O

### Phase 3: Middleware
**Objective**: Add cross-cutting concerns with middleware.
- [ ] Create a logging middleware (AgentMiddleware)
- [ ] Create a timing middleware (ChatMiddleware)
- [ ] Create a validation middleware (FunctionMiddleware)
- [ ] Attach middleware to the agent and verify execution order

### Phase 4: Sessions & Context
**Objective**: Add memory and dynamic context.
- [ ] Use AgentSession for multi-turn conversations
- [ ] Create a context provider for user preferences
- [ ] Verify the agent remembers context across turns
- [ ] Test session persistence

### Phase 5: Skills & MCP
**Objective**: Integrate external tools via MCP.
- [ ] Connect an MCP stdio server (e.g., filesystem)
- [ ] Create a custom MCP server exposing TaskFlow tools
- [ ] Register a skill bundle
- [ ] Test MCP tool discovery and execution

### Phase 6: Orchestrations
**Objective**: Coordinate multiple agents.
- [ ] Create a Sequential pipeline (plan -> execute -> review)
- [ ] Create a Handoff pattern with specialist agents
- [ ] Test orchestration end-to-end
- [ ] Compare patterns for your use case

### Phase 7: Workflows
**Objective**: Build deterministic, checkpointed workflows.
- [ ] Create Executor classes for workflow steps
- [ ] Build a workflow with WorkflowBuilder
- [ ] Enable checkpointing
- [ ] Add a HITL approval step
- [ ] Test workflow resume after failure

### Phase 8: Dynamic Agents
**Objective**: Define agents declaratively and discover them at runtime.
- [ ] Create a YAML agent definition
- [ ] Set up agent discovery
- [ ] Host an MCP server
- [ ] Test dynamic agent loading

### Phase 9: A2A Protocol
**Objective**: Expose agents for cross-framework interop.
- [ ] Create an A2A endpoint
- [ ] Generate an agent card
- [ ] Test with an A2A client
- [ ] Verify protocol compliance

### Phase 10: Production
**Objective**: Add observability and prepare for deployment.
- [ ] Add OpenTelemetry tracing
- [ ] Set up DevUI for testing
- [ ] Add structured error handling
- [ ] Run the full test suite
- [ ] Review production readiness checklist

## Output Format

After detecting the current phase, output:

```
Current Phase: N (<phase name>) - COMPLETE
Next Phase: N+1 (<phase name>)

Objectives:
<phase objectives>

Checklist:
<phase checklist with [ ] / [x] markers>

Suggested command: /<relevant-command>
```
