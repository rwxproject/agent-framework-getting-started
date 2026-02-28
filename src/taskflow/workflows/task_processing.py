"""Task processing workflow — classifies, routes, processes, and notifies.

Demonstrates a complete workflow using the Agent Framework's Executor model
with switch/case routing based on task classification.

Usage:
    from taskflow.workflows.task_processing import create_task_processing_workflow

    workflow = create_task_processing_workflow()
    result = await workflow.run("Fix the login page CSS")
"""

from dataclasses import dataclass
from typing import Any

from agent_framework import (
    Case,
    Default,
    Executor,
    WorkflowBuilder,
    WorkflowContext,
    handler,
)


@dataclass
class TaskClassification:
    """Result of classifying a task."""

    task_text: str
    category: str  # "bug", "feature", "docs", "ops"
    priority: str  # "low", "medium", "high", "critical"
    estimated_effort: str  # "small", "medium", "large"


@dataclass
class ProcessedTask:
    """Result of processing a task."""

    task_text: str
    classification: TaskClassification
    action_plan: list[str]
    assigned_to: str | None


@dataclass
class TaskNotification:
    """Notification about a completed task processing."""

    task_text: str
    status: str
    summary: str


class TaskClassifier(Executor):
    """Classifies incoming tasks by category, priority, and effort.

    Analyzes the task text and produces a structured classification
    used by downstream executors for routing and processing.
    """

    @handler
    async def classify(
        self, task_text: str, ctx: WorkflowContext[TaskClassification]
    ) -> None:
        """Classify a task based on its text description."""
        text_lower = task_text.lower()

        # Determine category
        if any(kw in text_lower for kw in ["bug", "fix", "broken", "error", "crash"]):
            category = "bug"
        elif any(kw in text_lower for kw in ["add", "feature", "new", "implement", "create"]):
            category = "feature"
        elif any(kw in text_lower for kw in ["doc", "readme", "guide", "tutorial"]):
            category = "docs"
        else:
            category = "ops"

        # Determine priority
        if any(kw in text_lower for kw in ["critical", "urgent", "asap", "crash", "down"]):
            priority = "critical"
        elif any(kw in text_lower for kw in ["important", "high", "security"]):
            priority = "high"
        elif any(kw in text_lower for kw in ["low", "minor", "nice to have"]):
            priority = "low"
        else:
            priority = "medium"

        # Determine effort
        if any(kw in text_lower for kw in ["simple", "typo", "small", "quick"]):
            effort = "small"
        elif any(kw in text_lower for kw in ["large", "refactor", "rewrite", "migration"]):
            effort = "large"
        else:
            effort = "medium"

        classification = TaskClassification(
            task_text=task_text,
            category=category,
            priority=priority,
            estimated_effort=effort,
        )
        await ctx.send_message(classification)


class TaskRouter(Executor):
    """Routes classified tasks to the appropriate processor.

    Uses the classification category to determine which processing
    path the task should follow via switch/case edges.
    """

    @handler
    async def route(
        self, classification: TaskClassification, ctx: WorkflowContext[TaskClassification]
    ) -> None:
        """Forward the classification to the next executor based on category."""
        await ctx.send_message(classification)


class BugProcessor(Executor):
    """Processes bug-type tasks with bug-specific action plans."""

    @handler
    async def process(
        self, classification: TaskClassification, ctx: WorkflowContext[ProcessedTask]
    ) -> None:
        """Create an action plan for bug fixes."""
        action_plan = [
            "Reproduce the issue",
            "Identify root cause",
            "Write failing test",
            "Implement fix",
            "Verify fix and run regression tests",
        ]
        result = ProcessedTask(
            task_text=classification.task_text,
            classification=classification,
            action_plan=action_plan,
            assigned_to="bug-team",
        )
        await ctx.send_message(result)


class FeatureProcessor(Executor):
    """Processes feature-type tasks with feature-specific action plans."""

    @handler
    async def process(
        self, classification: TaskClassification, ctx: WorkflowContext[ProcessedTask]
    ) -> None:
        """Create an action plan for new features."""
        action_plan = [
            "Write user story and acceptance criteria",
            "Design technical approach",
            "Implement feature",
            "Add tests and documentation",
            "Submit for review",
        ]
        result = ProcessedTask(
            task_text=classification.task_text,
            classification=classification,
            action_plan=action_plan,
            assigned_to="feature-team",
        )
        await ctx.send_message(result)


class DefaultProcessor(Executor):
    """Processes tasks that don't match specific categories."""

    @handler
    async def process(
        self, classification: TaskClassification, ctx: WorkflowContext[ProcessedTask]
    ) -> None:
        """Create a generic action plan."""
        action_plan = [
            "Review task requirements",
            "Plan implementation",
            "Execute",
            "Verify completion",
        ]
        result = ProcessedTask(
            task_text=classification.task_text,
            classification=classification,
            action_plan=action_plan,
            assigned_to="general-team",
        )
        await ctx.send_message(result)


class TaskNotifier(Executor):
    """Sends notification of task processing completion.

    Produces the final workflow output summarizing the processed task.
    """

    @handler
    async def notify(
        self, processed: ProcessedTask, ctx: WorkflowContext[TaskNotification]
    ) -> None:
        """Create a notification with the processing summary."""
        summary = (
            f"Task '{processed.task_text}' classified as {processed.classification.category} "
            f"({processed.classification.priority} priority). "
            f"Assigned to {processed.assigned_to}. "
            f"Action plan has {len(processed.action_plan)} steps."
        )
        notification = TaskNotification(
            task_text=processed.task_text,
            status="processed",
            summary=summary,
        )
        await ctx.yield_output(notification)


def create_task_processing_workflow() -> Any:
    """Create and return the task processing workflow.

    The workflow follows this pattern:
        TaskClassifier -> TaskRouter --(switch/case)--> BugProcessor --------> TaskNotifier
                                                   |--> FeatureProcessor ---->
                                                   |--> DefaultProcessor ---->

    Returns:
        A configured Workflow instance ready to run.
    """
    classifier = TaskClassifier(id="classifier")
    router = TaskRouter(id="router")
    bug_processor = BugProcessor(id="bug-processor")
    feature_processor = FeatureProcessor(id="feature-processor")
    default_processor = DefaultProcessor(id="default-processor")
    notifier = TaskNotifier(id="notifier")

    workflow = (
        WorkflowBuilder(start_executor=classifier)
        .add_edge(classifier, router)
        .add_switch_case_edge_group(
            router,
            [
                Case(lambda msg: getattr(msg, "category", None) == "bug", bug_processor),
                Case(lambda msg: getattr(msg, "category", None) == "feature", feature_processor),
                Default(default_processor),
            ],
        )
        .add_edge(bug_processor, notifier)
        .add_edge(feature_processor, notifier)
        .add_edge(default_processor, notifier)
        .build()
    )

    return workflow
