---
name: workflow-design
description: Workflow patterns with Executor, WorkflowBuilder, edges, checkpointing, and HITL
version: "1.1"
---

# Workflow Design

## Overview

Workflows provide deterministic, checkpointed execution for multi-step processes. Unlike orchestrations (where the LLM decides the flow), workflows follow explicit graph-based control flow with defined edges between steps.

## Key Concepts

### Executor and @handler

An `Executor` is a single step in a workflow. Define the processing method with the `@handler` decorator. It receives typed input and a `WorkflowContext` for forwarding data.

```python
from __future__ import annotations

from dataclasses import dataclass
from agent_framework import Executor, WorkflowContext, handler


@dataclass
class TriageResult:
    category: str
    data: str


class TriageStep(Executor):
    @handler
    async def process(self, input_text: str, ctx: WorkflowContext[TriageResult]) -> None:
        """Analyze input and route to the appropriate handler."""
        category = "urgent" if "urgent" in input_text.lower() else "normal"
        await ctx.send_message(TriageResult(category=category, data=input_text))
```

### WorkflowContext Methods

| Method | Purpose | When to Use |
|---|---|---|
| `ctx.send_message(data)` | Forward data to the next executor | Intermediate steps |
| `ctx.yield_output(data)` | Emit a final output from the workflow | Terminal executors |

### WorkflowBuilder

`WorkflowBuilder` assembles executors into a directed graph with edges.

```python
from agent_framework import WorkflowBuilder

step1 = Step1(id="step-1")
step2 = Step2(id="step-2")
step3 = Step3(id="step-3")

workflow = (
    WorkflowBuilder(start_executor=step1)
    .add_edge(step1, step2)
    .add_edge(step2, step3)
    .build()
)

result = await workflow.run("input data")
output = result.get_outputs()[0]
```

**Important:** `WorkflowRunResult` is a list of `WorkflowEvent`. Use `result.get_outputs()` to access the final outputs, not `result.output`.

### Edge Types

Four edge types connect executors:

```python
# Linear — simple sequential
builder.add_edge(step_a, step_b)

# Fan-out — parallel branches
builder.add_fan_out_edges(dispatcher, [analyzer1, analyzer2, analyzer3])

# Fan-in — aggregate parallel results
builder.add_fan_in_edges([analyzer1, analyzer2, analyzer3], aggregator)

# Switch/case — conditional routing
from agent_framework import Case, Default
builder.add_switch_case_edge_group(source, [
    Case(lambda msg: msg.category == "bug", bug_handler),
    Case(lambda msg: msg.category == "feature", feature_handler),
    Default(general_handler),
])
```

### Checkpointing

Checkpointing saves workflow state after each step, enabling resume-after-failure.

```python
from agent_framework import FileCheckpointStorage

storage = FileCheckpointStorage(".taskflow/checkpoints")

workflow = (
    WorkflowBuilder(start_executor=step1)
    .add_edge(step1, step2)
    .add_edge(step2, step3)
    .set_checkpoint_storage(storage)
    .build()
)
```

For testing, use `InMemoryCheckpointStorage`.

### Human-in-the-Loop (HITL)

HITL workflows pause execution at a designated step and wait for human input before continuing.

```python
class HumanReviewer(Executor):
    @handler
    async def review(self, request, ctx: WorkflowContext) -> None:
        decision = await ctx.request_user_input(
            prompt=f"Approve action: {request.action}?",
            timeout=300,
        )
        await ctx.send_message(decision)
```

Combined with checkpointing, HITL workflows can survive process restarts while waiting for human decisions.

## Patterns

- Use workflows when execution order must be deterministic and recoverable
- Use orchestrations when the LLM should decide the flow
- Keep executors focused on a single responsibility
- Use switch/case edges for branching logic, not complex logic in executors
- Enable checkpointing for any workflow that takes more than a few seconds
- Add HITL steps before irreversible actions (sending emails, deploying, etc.)

## Examples

### Linear Pipeline

```
InputParser ──> TextProcessor ──> (yield_output)
```

### Branching Pipeline

```
Classifier ──(question)──> QuestionHandler
           ──(command)───> CommandHandler
           ──(default)───> StatementHandler
```

### Fan-Out / Fan-In

```
Dispatcher ──┬──> SentimentAnalyzer ──┐
             ├──> LengthAnalyzer    ──┼──> Aggregator
             └──> KeywordAnalyzer   ──┘
```

### Approval Workflow

```
RequestCreator ──> HumanReviewer ──(approved)──> ApprovedHandler
                                 ──(rejected)──> RejectedHandler
```

## Common Pitfalls

- Using `result.output` — `WorkflowRunResult` has no `.output`; use `result.get_outputs()[0]`
- Missing start executor — `WorkflowBuilder(start_executor=...)` is required
- Unreachable executors — ensure every executor has at least one incoming edge (except start)
- Not enabling checkpointing — workflows without checkpointing lose all progress on failure
- HITL timeout — configure appropriate timeouts for human review steps
- Circular edges without exit conditions — can create infinite loops
