"""Planning group chat: Planner, Researcher, and Reviewer collaborate.

A group chat where agents take turns contributing to a shared
conversation, guided by an orchestrator agent.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient
from agent_framework.orchestrations import GroupChatBuilder

from taskflow.agents import (
    create_planner_agent,
    create_research_agent,
    create_review_agent,
)


def create_planning_group_chat(client: BaseChatClient) -> GroupChatBuilder:
    """Build a group chat orchestration for collaborative planning.

    Three agents -- planner, researcher, reviewer -- participate in a
    group chat moderated by an orchestrator agent that decides who
    speaks next.

    Args:
        client: The chat client for all agents.

    Returns:
        A built group chat workflow ready to run.
    """
    planner = create_planner_agent(client)
    researcher = create_research_agent(client)
    reviewer = create_review_agent(client)

    orchestrator_agent = Agent(
        client=client,
        name="moderator",
        instructions=(
            "You moderate a planning session between a planner, researcher, "
            "and reviewer. Decide which agent should speak next based on "
            "the conversation flow. End the conversation when the plan is "
            "complete and reviewed."
        ),
    )

    return GroupChatBuilder(
        participants=[planner, researcher, reviewer],
        orchestrator_agent=orchestrator_agent,
        max_rounds=10,
    ).build()
