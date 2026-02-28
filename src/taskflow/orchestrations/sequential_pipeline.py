"""Sequential pipeline: Planner -> Researcher -> Reviewer.

Each agent's output feeds into the next, creating a linear workflow
for structured project planning.
"""

from __future__ import annotations

from agent_framework import BaseChatClient
from agent_framework.orchestrations import SequentialBuilder

from taskflow.agents import (
    create_planner_agent,
    create_research_agent,
    create_review_agent,
)


def create_sequential_pipeline(client: BaseChatClient) -> SequentialBuilder:
    """Build a sequential orchestration: plan -> research -> review.

    Args:
        client: The chat client for all agents.

    Returns:
        A built sequential workflow ready to run.
    """
    planner = create_planner_agent(client)
    researcher = create_research_agent(client)
    reviewer = create_review_agent(client)

    return SequentialBuilder(
        participants=[planner, researcher, reviewer],
    ).build()
