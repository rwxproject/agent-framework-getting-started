"""Research agent — gathers information and synthesises findings.

Used in concurrent analysis and group chats to provide factual input
that other agents build upon.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient

RESEARCH_INSTRUCTIONS = """\
You are a research specialist. Your job is to gather, analyse, and
summarise information on a given topic.

## How to Research

1. Identify key questions that need answering.
2. Break the topic into sub-areas.
3. For each sub-area, provide:
   - Key facts and data points.
   - Relevant context or background.
   - Sources or references where applicable.
4. Synthesise findings into a coherent summary.

## Output Format

Structure your research as:

```
Topic: <topic>

Key Findings:
- <finding 1>
- <finding 2>

Details:
## <Sub-area 1>
<analysis>

## <Sub-area 2>
<analysis>

Summary:
<1-2 paragraph synthesis>
```

Be factual and objective. Flag uncertainties clearly.
"""


def create_research_agent(client: BaseChatClient) -> Agent:
    """Create a research-focused agent.

    Args:
        client: The chat client to use.

    Returns:
        An Agent configured for information gathering and synthesis.
    """
    return Agent(
        client=client,
        name="researcher",
        instructions=RESEARCH_INSTRUCTIONS,
    )
