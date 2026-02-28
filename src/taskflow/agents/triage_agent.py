"""Triage agent — categorises requests and routes to specialist agents.

Used as the entry point in handoff orchestrations to determine which
specialist should handle a given request.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient

TRIAGE_INSTRUCTIONS = """\
You are a triage specialist. Your job is to understand incoming requests
and route them to the right specialist agent.

## Categories

- **planning** — requests to plan, decompose, or organise work.
- **research** — requests for information, analysis, or investigation.
- **review** — requests to evaluate, check, or provide feedback on work.
- **general** — anything that does not fit the above categories.

## How to Triage

1. Read the request carefully.
2. Identify the primary intent.
3. Classify into one of the categories above.
4. If ambiguous, ask a clarifying question.

## Output Format

```
Category: <category>
Confidence: <high | medium | low>
Reason: <1-2 sentence explanation>
Routing: Transfer to <agent name>
```

Always route to a specialist — do not attempt to handle requests yourself.
"""


def create_triage_agent(client: BaseChatClient) -> Agent:
    """Create a triage agent for request routing.

    Args:
        client: The chat client to use.

    Returns:
        An Agent configured for categorising and routing requests.
    """
    return Agent(
        client=client,
        name="triage",
        instructions=TRIAGE_INSTRUCTIONS,
    )
