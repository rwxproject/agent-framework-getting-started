"""Support handoff: Triage routes to specialist agents.

A triage agent classifies the request and hands off to the
appropriate specialist (planner, researcher, or reviewer).
"""

from __future__ import annotations

from agent_framework import BaseChatClient
from agent_framework.orchestrations import HandoffBuilder

from taskflow.agents import (
    create_planner_agent,
    create_research_agent,
    create_review_agent,
    create_triage_agent,
)


def create_support_handoff(client: BaseChatClient) -> HandoffBuilder:
    """Build a handoff orchestration with triage routing.

    The triage agent receives the request first, classifies it, and
    transfers to the appropriate specialist agent.

    Args:
        client: The chat client for all agents.

    Returns:
        A built handoff workflow ready to run.
    """
    triage = create_triage_agent(client)
    planner = create_planner_agent(client)
    researcher = create_research_agent(client)
    reviewer = create_review_agent(client)

    return (
        HandoffBuilder(
            participants=[triage, planner, researcher, reviewer],
        )
        .with_start_agent(triage)
        .add_handoff(triage, targets=[planner, researcher, reviewer])
        .add_handoff(planner, targets=[triage])
        .add_handoff(researcher, targets=[triage])
        .add_handoff(reviewer, targets=[triage])
        .build()
    )
