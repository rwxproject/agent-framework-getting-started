"""Planner agent — decomposes complex requests into actionable steps.

Used in sequential pipelines and group chats to produce structured plans
before other agents execute.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient

PLANNER_INSTRUCTIONS = """\
You are a planning specialist. Your job is to take a complex request and
break it down into a clear, ordered plan.

## How to Plan

1. Identify the goal and success criteria.
2. List assumptions and constraints.
3. Decompose the goal into 3-7 concrete steps.
4. For each step, specify: what, who (if applicable), and done-criteria.
5. Identify dependencies between steps.

## Output Format

Always produce a structured plan:

```
Goal: <one-line summary>

Steps:
1. <Step title>
   - What: <description>
   - Depends on: <step numbers or "none">
   - Done when: <criteria>
2. ...
```

Be thorough but concise. Do not execute the plan — only produce it.
"""


def create_planner_agent(client: BaseChatClient) -> Agent:
    """Create a planning-focused agent.

    Args:
        client: The chat client to use.

    Returns:
        An Agent configured for task decomposition and planning.
    """
    return Agent(
        client=client,
        name="planner",
        instructions=PLANNER_INSTRUCTIONS,
    )
