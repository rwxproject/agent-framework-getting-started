---
name: add-executor
description: Generate a workflow Executor class for a workflow step
---

# /add-executor

Generate a new workflow Executor step class. Ask the user what the step should do.

## Steps

1. Ask the user for:
   - Executor name (PascalCase, e.g., `ValidateInput`)
   - What the step does
   - Input it expects from context
   - Output it produces (used by edges to route to next step)

2. Generate the executor in `src/taskflow/workflows/`:

```python
from __future__ import annotations

from typing import Any

from agent_framework import Executor


class <Name>Step(Executor):
    """<Description of what this workflow step does.>"""

    async def execute(self, context: dict[str, Any]) -> dict[str, Any]:
        """Execute this workflow step.

        Args:
            context: Workflow context containing input data and results from previous steps.

        Returns:
            Dict with results for this step. Include a 'next' key if conditional routing is needed.
        """
        input_data = context.get("<input_key>")

        # Step logic
        result = ...

        return {"<output_key>": result}
```

3. Export from `src/taskflow/workflows/__init__.py`.

4. Create a test in `tests/test_phase_07/`:

```python
from __future__ import annotations

import pytest
from taskflow.workflows.<module> import <Name>Step


@pytest.mark.asyncio
async def test_<name>_step():
    step = <Name>Step()
    result = await step.execute({"<input_key>": <test_value>})
    assert "<output_key>" in result
```

5. Show the user how to add this executor to a workflow:

```python
workflow = (
    WorkflowBuilder("my-workflow")
    .add_node("<name>", <Name>Step())
    ...
    .build()
)
```
