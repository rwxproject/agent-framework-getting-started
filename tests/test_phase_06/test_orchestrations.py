"""Tests for Phase 6 orchestration builder functions."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


def _mock_client() -> MagicMock:
    """Create a mock BaseChatClient."""
    return MagicMock()


class TestAgentFactories:
    """Test that agent factory functions return valid Agent instances."""

    def test_create_planner_agent(self) -> None:
        from taskflow.agents.planner_agent import create_planner_agent

        agent = create_planner_agent(_mock_client())
        assert agent is not None
        assert agent.name == "planner"

    def test_create_research_agent(self) -> None:
        from taskflow.agents.research_agent import create_research_agent

        agent = create_research_agent(_mock_client())
        assert agent is not None
        assert agent.name == "researcher"

    def test_create_review_agent(self) -> None:
        from taskflow.agents.review_agent import create_review_agent

        agent = create_review_agent(_mock_client())
        assert agent is not None
        assert agent.name == "reviewer"

    def test_create_triage_agent(self) -> None:
        from taskflow.agents.triage_agent import create_triage_agent

        agent = create_triage_agent(_mock_client())
        assert agent is not None
        assert agent.name == "triage"


class TestOrchestrationBuilders:
    """Test that orchestration builders produce valid objects."""

    def test_sequential_pipeline_builds(self) -> None:
        from taskflow.orchestrations.sequential_pipeline import create_sequential_pipeline

        orchestration = create_sequential_pipeline(_mock_client())
        assert orchestration is not None

    def test_concurrent_analysis_builds(self) -> None:
        from taskflow.orchestrations.concurrent_analysis import create_concurrent_analysis

        orchestration = create_concurrent_analysis(_mock_client())
        assert orchestration is not None

    def test_support_handoff_builds(self) -> None:
        from taskflow.orchestrations.support_handoff import create_support_handoff

        orchestration = create_support_handoff(_mock_client())
        assert orchestration is not None

    def test_planning_group_chat_builds(self) -> None:
        from taskflow.orchestrations.planning_group_chat import create_planning_group_chat

        orchestration = create_planning_group_chat(_mock_client())
        assert orchestration is not None

    def test_magentic_planner_builds(self) -> None:
        from taskflow.orchestrations.magentic_planner import create_magentic_planner

        orchestration = create_magentic_planner(_mock_client())
        assert orchestration is not None


class TestAgentsInit:
    """Test that the agents __init__ exports are correct."""

    def test_agents_package_exports(self) -> None:
        from taskflow.agents import (
            create_planner_agent,
            create_research_agent,
            create_review_agent,
            create_triage_agent,
        )

        assert callable(create_planner_agent)
        assert callable(create_research_agent)
        assert callable(create_review_agent)
        assert callable(create_triage_agent)


class TestOrchestrationsInit:
    """Test that the orchestrations __init__ exports are correct."""

    def test_orchestrations_package_exports(self) -> None:
        from taskflow.orchestrations import (
            create_concurrent_analysis,
            create_magentic_planner,
            create_planning_group_chat,
            create_sequential_pipeline,
            create_support_handoff,
        )

        assert callable(create_concurrent_analysis)
        assert callable(create_magentic_planner)
        assert callable(create_planning_group_chat)
        assert callable(create_sequential_pipeline)
        assert callable(create_support_handoff)
