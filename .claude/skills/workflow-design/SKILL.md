---
name: workflow-design
description: Workflow patterns with Executor, WorkflowBuilder, edges, checkpointing, and HITL
version: "1.0"
---

# Workflow Design

## Overview

Workflows provide deterministic, checkpointed execution for multi-step processes. Unlike orchestrations (where the LLM decides the flow), workflows follow explicit graph-based control flow with defined edges between steps.

## Key Concepts

### Executor

An `Executor` is a single step in a workflow. It receives context and returns a result that determines the next step.

```python
from __future__ import annotations

from agent_framework import Executor

class TriageStep(Executor):
    async def execute(self, context):
        """Analyze the input and determine which path to take."""
        input_text = context.get("input")
        if "urgent" in input_text.lower():
            return {"next": "urgent_handler", "data": input_text}
        return {"next": "normal_handler", "data": input_text}
```

### WorkflowBuilder

`WorkflowBuilder` assembles executors into a directed graph with edges.

```python
from agent_framework import WorkflowBuilder

workflow = (
    WorkflowBuilder("task-processing")
    .add_node("triage", TriageStep())
    .add_node("urgent_handler", UrgentStep())
    .add_node("normal_handler", NormalStep())
    .add_node("finalize", FinalizeStep())
    .add_edge("triage", "urgent_handler", condition=lambda r: r["next"] == "urgent_handler")
    .add_edge("triage", "normal_handler", condition=lambda r: r["next"] == "normal_handler")
    .add_edge("urgent_handler", "finalize")
    .add_edge("normal_handler", "finalize")
    .set_entry("triage")
    .build()
)

result = await workflow.run({"input": "Urgent: server is down"})
```

### Edges

Edges connect nodes and can be:
- **Unconditional** — always follow this edge (when there is only one outgoing edge)
- **Conditional** — follow based on the result of the source node

```python
# Unconditional
.add_edge("step_a", "step_b")

# Conditional
.add_edge("step_a", "step_b", condition=lambda result: result["status"] == "ok")
.add_edge("step_a", "step_error", condition=lambda result: result["status"] == "error")
```

### Checkpointing

Checkpointing saves workflow state after each step, enabling resume-after-failure.

```python
workflow = (
    WorkflowBuilder("reliable-pipeline")
    .enable_checkpointing(storage="file", directory=".taskflow/checkpoints")
    .add_node("step1", Step1())
    .add_node("step2", Step2())
    .add_edge("step1", "step2")
    .set_entry("step1")
    .build()
)

# If step2 fails, re-running will resume from step2 (step1 result is checkpointed)
result = await workflow.run({"input": "data"}, run_id="run-001")
```

### Human-in-the-Loop (HITL)

HITL pauses the workflow at a designated step and waits for human input before continuing.

```python
class ApprovalStep(Executor):
    async def execute(self, context):
        """Pause for human approval."""
        return {"requires_approval": True, "summary": context.get("plan")}

workflow = (
    WorkflowBuilder("approval-workflow")
    .add_node("plan", PlanStep())
    .add_node("approve", ApprovalStep(), hitl=True)
    .add_node("execute", ExecuteStep())
    .add_edge("plan", "approve")
    .add_edge("approve", "execute")
    .set_entry("plan")
    .enable_checkpointing(storage="file")
    .build()
)
```

When the workflow reaches the `approve` node, it checkpoints and returns. A human reviews and resumes:

```python
await workflow.resume(run_id="run-001", approval={"approved": True})
```

## Patterns

- Use workflows when execution order must be deterministic and recoverable
- Use orchestrations when the LLM should decide the flow
- Keep executors focused on a single responsibility
- Use conditional edges for branching logic, not complex logic in executors
- Enable checkpointing for any workflow that takes more than a few seconds
- Add HITL steps before irreversible actions (sending emails, deploying, etc.)

## Examples

### Linear Pipeline

```
[ingest] --> [validate] --> [process] --> [store]
```

### Branching Pipeline

```
[triage] --urgent--> [escalate] --> [notify]
         --normal--> [queue]    --> [notify]
```

### Approval Workflow

```
[plan] --> [approve (HITL)] --> [execute] --> [report]
```

## Common Pitfalls

- Missing entry point — every workflow must have `.set_entry()`
- Unreachable nodes — ensure every node has at least one incoming edge (except entry)
- Missing edge conditions — if a node has multiple outgoing edges, all must have conditions
- Not enabling checkpointing — workflows without checkpointing lose all progress on failure
- HITL timeout — configure appropriate timeouts for human review steps
- Circular edges without exit conditions — can create infinite loops
