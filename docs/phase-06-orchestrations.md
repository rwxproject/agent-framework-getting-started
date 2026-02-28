# Phase 6 — Multi-Agent Orchestrations

Orchestrations coordinate multiple agents to tackle complex tasks.
The framework provides five patterns, each suited to different scenarios.

## Overview

```
+-------------------+---------------------------------------------+
| Pattern           | When to Use                                 |
+-------------------+---------------------------------------------+
| Sequential        | Linear workflows: A -> B -> C               |
| Concurrent        | Parallel analysis from multiple perspectives|
| Handoff           | Routing/triage to specialist agents         |
| Group Chat        | Collaborative conversation among agents     |
| Magentic-One      | Dynamic, adaptive multi-agent coordination  |
+-------------------+---------------------------------------------+
```

## 1. Sequential Pipeline

Agents execute in order. Each agent's output becomes the next agent's input.

```
  +----------+      +------------+      +----------+
  | Planner  | ---> | Researcher | ---> | Reviewer |
  +----------+      +------------+      +----------+
```

```python
from agent_framework.orchestrations import SequentialBuilder

workflow = SequentialBuilder(
    participants=[planner, researcher, reviewer],
).build()
result = await workflow.run("Plan a notification service")
```

**Use when:** Work flows linearly and each stage builds on the previous.

## 2. Concurrent Analysis

Multiple agents work on the same input simultaneously.

```
                  +------------------+
              +-->| Tech Researcher  |---+
              |   +------------------+   |
  +-------+   |   +------------------+   |   +---------+
  | Input |---+-->| Market Researcher|---+--->| Results |
  +-------+   |   +------------------+   |   +---------+
              |   +------------------+   |
              +-->| Risk Researcher  |---+
                  +------------------+
```

```python
from agent_framework.orchestrations import ConcurrentBuilder

workflow = ConcurrentBuilder(
    participants=[tech_researcher, market_researcher, risk_researcher],
).build()
result = await workflow.run("Evaluate AI code review tool")
```

**Use when:** Multiple independent analyses are needed and speed matters.

## 3. Handoff

A triage agent routes requests to specialists.

```
                +----------+
            +-->| Planner  |
            |   +----------+
  +--------+|   +------------+
  | Triage |+--->| Researcher |
  +--------+|   +------------+
            |   +----------+
            +-->| Reviewer |
                +----------+
```

```python
from agent_framework.orchestrations import HandoffBuilder

workflow = (
    HandoffBuilder(
        participants=[triage, planner, researcher, reviewer],
    )
    .with_start_agent(triage)
    .add_handoff(triage, targets=[planner, researcher, reviewer])
    .add_handoff(planner, targets=[triage])
    .build()
)
```

**Use when:** Different request types need different expertise.

## 4. Group Chat

Agents participate in a moderated multi-turn conversation.

```
  +----------+    +------------+    +----------+
  | Planner  |<-->| Researcher |<-->| Reviewer |
  +----------+    +------------+    +----------+
       ^               ^                ^
       |               |                |
       +-------+-------+-------+-------+
               |  Orchestrator  |
               +---------------+
```

```python
from agent_framework.orchestrations import GroupChatBuilder

workflow = GroupChatBuilder(
    participants=[planner, researcher, reviewer],
    orchestrator_agent=moderator_agent,
    max_rounds=10,
).build()
```

**Use when:** Agents need to build on each other's contributions iteratively.

## 5. Magentic-One

Dynamic orchestration where agent selection adapts to the conversation.

```
  +-------------------------------------------+
  |            Magentic Controller             |
  |  (dynamically selects next agent)         |
  +-------------------------------------------+
       |            |             |
  +----------+ +------------+ +----------+
  | Planner  | | Researcher | | Reviewer |
  +----------+ +------------+ +----------+
```

```python
from agent_framework.orchestrations import MagenticBuilder

workflow = MagenticBuilder(
    participants=[planner, researcher, reviewer],
).build()
```

**Use when:** Complex tasks where the optimal agent sequence cannot be
predetermined.

## TerminationCondition

Control when orchestrations stop:

```python
from agent_framework.orchestrations import TerminationCondition

# Handoff example with termination:
workflow = (
    HandoffBuilder(participants=[...])
    .with_termination_condition(my_condition)
    .build()
)
```

## Best Practices

1. **Start simple** -- use Sequential before Group Chat or Magentic.
2. **Specialise agents** -- each agent should have a focused role.
3. **Limit turns** -- set max rounds to prevent runaway conversations.
4. **Test incrementally** -- verify each agent alone before orchestrating.
5. **Monitor costs** -- multi-agent runs multiply API calls; use
   concurrent patterns to save wall-clock time.
