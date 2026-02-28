"""Magentic planner: Sophisticated multi-agent orchestration.

Uses the Magentic-One pattern where a lead agent coordinates
specialists dynamically based on the evolving conversation.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient
from agent_framework.orchestrations import MagenticBuilder

from taskflow.agents import (
    create_planner_agent,
    create_research_agent,
    create_review_agent,
)


def create_magentic_planner(client: BaseChatClient) -> MagenticBuilder:
    """Build a Magentic-One orchestration for complex planning tasks.

    The Magentic pattern dynamically selects which agent acts next
    based on the current state of the conversation and task progress.
    A manager agent coordinates the participants.

    Args:
        client: The chat client for all agents.

    Returns:
        A built Magentic workflow ready to run.
    """
    planner = create_planner_agent(client)
    researcher = create_research_agent(client)
    reviewer = create_review_agent(client)

    # The manager agent coordinates which participant acts next
    manager_agent = Agent(
        client=client,
        name="magentic-manager",
        instructions=(
            "You are the orchestration manager. Coordinate the planner, "
            "researcher, and reviewer to accomplish the user's task. "
            "Select which agent should act next based on progress."
        ),
    )

    return MagenticBuilder(
        participants=[planner, researcher, reviewer],
        manager_agent=manager_agent,
    ).build()
