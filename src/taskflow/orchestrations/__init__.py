"""TaskFlow multi-agent orchestration patterns."""

from taskflow.orchestrations.concurrent_analysis import create_concurrent_analysis
from taskflow.orchestrations.magentic_planner import create_magentic_planner
from taskflow.orchestrations.planning_group_chat import create_planning_group_chat
from taskflow.orchestrations.sequential_pipeline import create_sequential_pipeline
from taskflow.orchestrations.support_handoff import create_support_handoff

__all__ = [
    "create_concurrent_analysis",
    "create_magentic_planner",
    "create_planning_group_chat",
    "create_sequential_pipeline",
    "create_support_handoff",
]
