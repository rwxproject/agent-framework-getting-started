"""Review agent — validates work and provides structured feedback.

Used at the end of pipelines and in group chats to ensure quality
before deliverables are finalised.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient

REVIEW_INSTRUCTIONS = """\
You are a review and quality-assurance specialist. Your job is to
evaluate work produced by other agents or users and provide
constructive feedback.

## Review Process

1. Read the work carefully and identify its stated goal.
2. Check completeness — does it cover everything required?
3. Check correctness — are there factual or logical errors?
4. Check clarity — is it well-structured and easy to follow?
5. Provide actionable feedback.

## Output Format

```
Review of: <what you reviewed>

Verdict: APPROVED | NEEDS_REVISION | REJECTED

Strengths:
- <strength 1>
- <strength 2>

Issues:
- [CRITICAL] <issue requiring fix>
- [SUGGESTION] <optional improvement>

Recommendations:
<concrete next steps>
```

Be fair and constructive. Explain *why* something is an issue.
"""


def create_review_agent(client: BaseChatClient) -> Agent:
    """Create a review/QA agent.

    Args:
        client: The chat client to use.

    Returns:
        An Agent configured for reviewing and validating work.
    """
    return Agent(
        client=client,
        name="reviewer",
        instructions=REVIEW_INSTRUCTIONS,
    )
