---
name: add-tool
description: Generate a new @tool function with proper type hints and docstring
---

# /add-tool

Generate a new tool function for the TaskFlow agent. Ask the user what the tool should do if not specified.

## Steps

1. Ask the user for:
   - Tool name (snake_case function name)
   - What the tool does (one sentence)
   - Parameters (name, type, description for each)
   - Return type

2. Generate the tool function in `src/taskflow/tools/`:
   - If the tools directory only has `__init__.py`, create a new file for the tool
   - If there are existing tool modules, ask where to place the new tool or create a new file

3. Use this template:

```python
from __future__ import annotations

from agent_framework import tool


@tool
async def <tool_name>(<params>) -> <return_type>:
    """<One-line description of what the tool does.>

    Args:
        <param>: <Description>.
    """
    # TODO: Implement
    ...
```

4. Register the tool by adding it to the appropriate `__init__.py` exports.

5. Create a test in the corresponding phase test directory:

```python
from __future__ import annotations

import pytest
from taskflow.tools.<module> import <tool_name>


@pytest.mark.asyncio
async def test_<tool_name>():
    result = await <tool_name>.handler(<test_args>)
    assert result is not None
```

6. Run the test: `uv run pytest tests/ -k test_<tool_name> -v`

## Rules

- Always use `@tool` decorator from `agent_framework`
- Always use `async def`
- Always include a docstring (the LLM uses it as the tool description)
- Always type-hint every parameter and the return type
- Use Pydantic models from `taskflow.models` for structured input/output when appropriate
