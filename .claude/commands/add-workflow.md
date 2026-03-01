---
name: add-workflow
description: Generate a complete workflow with WorkflowBuilder, executors, and edges
---

# /add-workflow

Generate a complete workflow definition using WorkflowBuilder with Executor classes and typed edges. Ask the user about the workflow's purpose and steps.

## Steps

1. Ask the user for:
   - Workflow name
   - Steps (in order) and what each does
   - Edge types needed (linear, fan-out/fan-in, switch/case)
   - Whether checkpointing is needed
   - Whether any HITL (human-in-the-loop) approval steps are needed

2. Generate dataclass message types for data passed between executors.

3. Generate executor classes for each step using the `@handler` pattern:

```python
from __future__ import annotations

from dataclasses import dataclass
from agent_framework import Executor, WorkflowContext, handler


@dataclass
class StepInput:
    data: str

@dataclass
class StepOutput:
    result: str


class MyStep(Executor):
    @handler
    async def process(self, input_data: StepInput, ctx: WorkflowContext[StepOutput]) -> None:
        output = StepOutput(result=input_data.data.upper())
        await ctx.send_message(output)  # or ctx.yield_output(output) for terminal steps
```

4. Generate the workflow builder in `src/taskflow/workflows/`:

```python
from __future__ import annotations

from agent_framework import WorkflowBuilder

from taskflow.workflows.<executors_module> import StepA, StepB, StepC


def create_<workflow_name>_workflow():
    """Create the <workflow_name> workflow.

    Flow: step_a -> step_b -> step_c
    """
    step_a = StepA(id="step-a")
    step_b = StepB(id="step-b")
    step_c = StepC(id="step-c")

    return (
        WorkflowBuilder(start_executor=step_a)
        .add_edge(step_a, step_b)
        .add_edge(step_b, step_c)
        .build()
    )
```

5. If checkpointing was requested, add:
   ```python
   from agent_framework import FileCheckpointStorage

   storage = FileCheckpointStorage(".taskflow/checkpoints")
   # ... in the builder chain:
   .set_checkpoint_storage(storage)
   ```

6. If switch/case branching was requested, add:
   ```python
   from agent_framework import Case, Default

   .add_switch_case_edge_group(router, [
       Case(lambda msg: msg.category == "a", handler_a),
       Case(lambda msg: msg.category == "b", handler_b),
       Default(default_handler),
   ])
   ```

7. Create a test in `tests/test_phase_07/` that runs the workflow end-to-end.

8. Create a runnable example in `examples/07_workflows/`:

```python
import asyncio
from taskflow.workflows.<module> import create_<workflow_name>_workflow


async def main():
    workflow = create_<workflow_name>_workflow()
    result = await workflow.run("test input")
    output = result.get_outputs()[0]
    print(output)


if __name__ == "__main__":
    asyncio.run(main())
```

**Important:** `WorkflowRunResult` is a list of `WorkflowEvent`. Always use `result.get_outputs()` to access outputs, not `result.output`.
