"""Concurrent analysis: Multiple research agents working in parallel.

Runs several research agents simultaneously on different aspects of
a problem, then collects all results.
"""

from __future__ import annotations

from agent_framework import Agent, BaseChatClient
from agent_framework.orchestrations import ConcurrentBuilder


def create_concurrent_analysis(client: BaseChatClient) -> ConcurrentBuilder:
    """Build a concurrent orchestration with specialised researchers.

    Creates three research agents, each focused on a different aspect:
    technical feasibility, market analysis, and risk assessment.

    Args:
        client: The chat client for all agents.

    Returns:
        A built concurrent workflow ready to run.
    """
    tech_researcher = Agent(
        client=client,
        name="tech-researcher",
        instructions=(
            "You are a technical feasibility researcher. Analyse the "
            "technical aspects of the given topic: architecture, tools, "
            "implementation complexity, and technical risks."
        ),
    )

    market_researcher = Agent(
        client=client,
        name="market-researcher",
        instructions=(
            "You are a market research analyst. Analyse the market "
            "aspects of the given topic: target audience, competitors, "
            "market size, and go-to-market considerations."
        ),
    )

    risk_researcher = Agent(
        client=client,
        name="risk-researcher",
        instructions=(
            "You are a risk assessment specialist. Identify and evaluate "
            "risks for the given topic: likelihood, impact, mitigation "
            "strategies, and contingency plans."
        ),
    )

    return ConcurrentBuilder(
        participants=[tech_researcher, market_researcher, risk_researcher],
    ).build()
