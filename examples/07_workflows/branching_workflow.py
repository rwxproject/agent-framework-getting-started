"""Branching workflow — route to different executors based on conditions.

Demonstrates SwitchCaseEdgeGroup for conditional routing within a workflow.
Tasks are classified and routed to specialized handlers based on their type.

Usage:
    uv run python examples/07_workflows/branching_workflow.py
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

from agent_framework import (
    Case,
    Default,
    Executor,
    WorkflowBuilder,
    WorkflowContext,
    handler,
)


@dataclass
class ClassifiedItem:
    """An item with a classification label."""

    text: str
    category: str  # "question", "command", "statement"


@dataclass
class HandledResult:
    """Result from a category-specific handler."""

    text: str
    category: str
    response: str


class Classifier(Executor):
    """Classifies input text into categories."""

    @handler
    async def classify(self, text: str, ctx: WorkflowContext[ClassifiedItem]) -> None:
        """Classify the input text."""
        if text.strip().endswith("?"):
            category = "question"
        elif text.strip().startswith(("/", "!")):
            category = "command"
        else:
            category = "statement"

        await ctx.send_message(ClassifiedItem(text=text, category=category))


class QuestionHandler(Executor):
    """Handles question-type inputs."""

    @handler
    async def handle(self, item: ClassifiedItem, ctx: WorkflowContext[HandledResult]) -> None:
        """Process a question."""
        result = HandledResult(
            text=item.text,
            category="question",
            response=f"That's an interesting question: '{item.text}' — let me look into it.",
        )
        await ctx.yield_output(result)


class CommandHandler(Executor):
    """Handles command-type inputs."""

    @handler
    async def handle(self, item: ClassifiedItem, ctx: WorkflowContext[HandledResult]) -> None:
        """Process a command."""
        result = HandledResult(
            text=item.text,
            category="command",
            response=f"Executing command: '{item.text}'",
        )
        await ctx.yield_output(result)


class StatementHandler(Executor):
    """Handles statement-type inputs (default fallback)."""

    @handler
    async def handle(self, item: ClassifiedItem, ctx: WorkflowContext[HandledResult]) -> None:
        """Process a statement."""
        result = HandledResult(
            text=item.text,
            category="statement",
            response=f"Noted: '{item.text}'",
        )
        await ctx.yield_output(result)


async def main() -> None:
    # Build executors
    classifier = Classifier(id="classifier")
    question_handler = QuestionHandler(id="question-handler")
    command_handler = CommandHandler(id="command-handler")
    statement_handler = StatementHandler(id="statement-handler")

    # Build workflow with switch/case branching
    workflow = (
        WorkflowBuilder(start_executor=classifier)
        .add_switch_case_edges(
            classifier,
            [
                Case(lambda msg: getattr(msg, "category", None) == "question", question_handler),
                Case(lambda msg: getattr(msg, "category", None) == "command", command_handler),
                Default(statement_handler),
            ],
        )
        .build()
    )

    # Test with different input types
    test_inputs = [
        "What is the Agent Framework?",
        "/deploy production",
        "The project is going well.",
    ]

    print("=== Branching Workflow (Switch/Case) ===\n")
    for text in test_inputs:
        result = await workflow.run(text)
        output = result.get_outputs()[0]
        print(f"  Input:    {output.text}")
        print(f"  Category: {output.category}")
        print(f"  Response: {output.response}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
