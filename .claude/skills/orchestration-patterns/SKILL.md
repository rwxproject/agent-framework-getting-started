---
name: orchestration-patterns
description: Multi-agent orchestration pattern selection and implementation guide
version: "1.0"
---

# Orchestration Patterns

## Overview

Orchestrations coordinate multiple agents to solve complex tasks. The framework provides five patterns via builder classes. Choose the simplest pattern that solves the problem.

## Key Concepts

### Pattern Selection Guide

| Pattern      | Use When                                        | Agents See   | Control Flow       |
|-------------|------------------------------------------------|-------------|-------------------|
| Sequential  | Steps must happen in order                      | Previous output | Linear chain      |
| Concurrent  | Steps are independent, can run in parallel      | Same input   | Fan-out / fan-in  |
| Handoff     | Different specialists handle different subtasks | Transfer context | Conditional routing |
| GroupChat   | Agents need to discuss and deliberate           | Full conversation | Round-robin / moderated |
| Magentic    | Complex dynamic routing by a lead agent         | Varies       | Lead-directed     |

### Sequential

Agents run in order. Each agent receives the previous agent's output as input.

```python
from agent_framework_orchestrations import SequentialBuilder

pipeline = (
    SequentialBuilder()
    .add_agent(planner)
    .add_agent(coder)
    .add_agent(reviewer)
    .build()
)
result = await pipeline.run("Build a REST API for task management")
```

Best for: pipelines, refinement chains, plan-then-execute.

### Concurrent

Agents run in parallel on the same input. Results are collected and merged.

```python
from agent_framework_orchestrations import ConcurrentBuilder

parallel = (
    ConcurrentBuilder()
    .add_agent(security_reviewer)
    .add_agent(performance_reviewer)
    .add_agent(style_reviewer)
    .build()
)
result = await parallel.run("Review this pull request: ...")
```

Best for: independent analyses, voting, diverse perspectives.

### Handoff

Agents transfer control to specialists based on conditions. A triage agent routes to the right specialist.

```python
from agent_framework_orchestrations import HandoffBuilder

handoff = (
    HandoffBuilder()
    .set_triage_agent(router)
    .add_agent(task_specialist, condition="task management requests")
    .add_agent(calendar_specialist, condition="calendar and scheduling requests")
    .add_agent(report_specialist, condition="reporting and analytics requests")
    .build()
)
result = await handoff.run("Schedule a meeting for the team review")
```

Best for: customer service, routing by intent, specialized domains.

### GroupChat

Agents participate in a shared conversation, taking turns to contribute.

```python
from agent_framework_orchestrations import GroupChatBuilder

chat = (
    GroupChatBuilder()
    .add_agent(architect)
    .add_agent(developer)
    .add_agent(tester)
    .set_max_rounds(5)
    .build()
)
result = await chat.run("Design the authentication system")
```

Best for: brainstorming, design reviews, multi-perspective analysis.

### Magentic

A lead agent dynamically assigns tasks to sub-agents and synthesizes results.

```python
from agent_framework_orchestrations import MagenticBuilder

magentic = (
    MagenticBuilder()
    .set_lead(project_manager)
    .add_agent(researcher)
    .add_agent(writer)
    .add_agent(editor)
    .build()
)
result = await magentic.run("Create a technical blog post about agent orchestration")
```

Best for: complex multi-step projects where the lead agent decides the workflow dynamically.

## Patterns

- Start with Sequential — it covers most multi-step tasks
- Use Concurrent when agents do not depend on each other
- Use Handoff when you have clearly distinct specialist domains
- Use GroupChat when agents need to react to each other's outputs
- Combine orchestrations: a Sequential pipeline can include a Concurrent step
- Each agent in an orchestration can have its own tools and middleware

## Common Pitfalls

- Over-engineering: using GroupChat when Sequential would suffice
- Handoff routing failures: ensure the triage agent has clear routing criteria
- Concurrent result merging: the final output needs a strategy for combining parallel results
- Infinite loops in GroupChat: always set `max_rounds` to prevent runaway conversations
- Agent instruction overlap: specialists should have clearly distinct responsibilities
