---
name: add-workflow
description: Generate a complete workflow with WorkflowBuilder, nodes, and edges
---

# /add-workflow

Generate a complete workflow definition using WorkflowBuilder. Ask the user about the workflow's purpose and steps.

## Steps

1. Ask the user for:
   - Workflow name
   - Steps (in order) and what each does
   - Branching conditions (if any)
   - Whether checkpointing is needed
   - Whether any HITL (human-in-the-loop) approval steps are needed

2. Generate executor classes for each step (use `/add-executor` pattern for each).

3. Generate the workflow builder in `src/taskflow/workflows/`:

```python
from __future__ import annotations

from agent_framework import WorkflowBuilder

from taskflow.workflows.<executors_module> import StepA, StepB, StepC


def create_<workflow_name>_workflow():
    """Create the <workflow_name> workflow.

    Flow: step_a -> step_b -> step_c
    """
    return (
        WorkflowBuilder("<workflow-name>")
        .add_node("step_a", StepA())
        .add_node("step_b", StepB())
        .add_node("step_c", StepC())
        .add_edge("step_a", "step_b")
        .add_edge("step_b", "step_c")
        .set_entry("step_a")
        .build()
    )
```

4. If checkpointing was requested, add:
   ```python
   .enable_checkpointing(storage="file", directory=".taskflow/checkpoints")
   ```

5. If HITL was requested, add `hitl=True` to the approval node:
   ```python
   .add_node("approve", ApprovalStep(), hitl=True)
   ```

6. Create a test in `tests/test_phase_07/` that runs the workflow end-to-end.

7. Create a runnable example in `examples/` showing how to execute the workflow:

```python
import asyncio
from taskflow.workflows.<module> import create_<workflow_name>_workflow

async def main():
    workflow = create_<workflow_name>_workflow()
    result = await workflow.run({"input": "test data"})
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```
