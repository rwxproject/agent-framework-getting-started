# Phase 7: Workflows

Workflows in the Agent Framework let you compose multi-step processing pipelines using **Executors** — units of work connected by typed edges. This phase covers the Executor model, edge types, and advanced patterns like fan-out/fan-in and human-in-the-loop.

## Core Concepts

### Executors and @handler

An Executor is a class that processes input and produces output within a workflow. Use the `@handler` decorator to mark the processing method:

```python
from agent_framework import Executor, WorkflowContext, handler

class MyExecutor(Executor):
    @handler
    async def process(self, input_data: str, ctx: WorkflowContext[OutputType]) -> None:
        result = transform(input_data)
        await ctx.send_message(result)     # send to next executor
        # or
        await ctx.yield_output(result)     # produce final workflow output
```

- `ctx.send_message(msg)` — forwards data to the next executor in the graph
- `ctx.yield_output(result)` — produces final output and ends the workflow branch

### WorkflowBuilder

Build workflows by connecting executors with edges:

```python
from agent_framework import WorkflowBuilder

workflow = (
    WorkflowBuilder(start_executor=step1)
    .add_edge(step1, step2)
    .add_edge(step2, step3)
    .build()
)
result = await workflow.run("input")
output = result.get_outputs()[0]  # WorkflowRunResult is a list; use get_outputs()
```

## Edge Types

### Linear Edges

Simple sequential connections:

```python
builder.add_edge(executor_a, executor_b)
```

### Switch/Case Edges

Route to different executors based on conditions:

```python
from agent_framework import Case, Default

builder.add_switch_case_edges(router, [
    Case(lambda msg: msg.category == "bug", bug_handler),
    Case(lambda msg: msg.category == "feature", feature_handler),
    Default(general_handler),
])
```

### Fan-Out / Fan-In

Run executors in parallel and aggregate results:

```python
# Fan out: send same input to multiple executors
builder.add_fan_out_edges(dispatcher, [analyzer1, analyzer2, analyzer3])

# Fan in: collect all results into one executor
builder.add_fan_in_edges([analyzer1, analyzer2, analyzer3], aggregator)
```

## Human-in-the-Loop (HITL)

HITL workflows pause execution to wait for human input:

1. An executor creates an approval/review request
2. The workflow pauses at the review step
3. A human provides input (approve, reject, modify)
4. The workflow resumes based on the human decision

See `examples/07_workflows/human_in_the_loop.py` and `src/taskflow/workflows/approval_flow.py`.

## Checkpointing and Recovery

Use checkpoint storage to persist workflow state:

```python
from agent_framework import FileCheckpointStorage

storage = FileCheckpointStorage("./checkpoints")
workflow = builder.set_checkpoint_storage(storage).build()
```

Benefits:
- Resume after crashes
- Skip completed steps on retry
- Audit trail of execution
- Support long-running workflows

For testing, use `InMemoryCheckpointStorage`.

## Best Practices

1. **Keep executors focused** — each executor should do one thing well
2. **Use typed dataclasses** for messages between executors
3. **Prefer switch/case** over manual if/else routing
4. **Add checkpointing** to any workflow that takes more than a few seconds
5. **Use fan-out/fan-in** for independent parallel work, not sequential loops
6. **Test with InMemoryCheckpointStorage** to avoid filesystem side effects

## Examples

| Example | Pattern | File |
|---------|---------|------|
| Basic linear | Input -> Process -> Output | `examples/07_workflows/basic_workflow.py` |
| Branching | Switch/Case routing | `examples/07_workflows/branching_workflow.py` |
| Fan-out/fan-in | Parallel + aggregation | `examples/07_workflows/fan_out_fan_in.py` |
| HITL | Approval workflow | `examples/07_workflows/human_in_the_loop.py` |
| Checkpoints | Persist and resume | `examples/07_workflows/checkpoint_resume.py` |
