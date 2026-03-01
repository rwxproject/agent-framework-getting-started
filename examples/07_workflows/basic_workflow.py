"""Basic workflow — simple linear executor chain.

Demonstrates the foundational workflow pattern: Input -> Process -> Output
using Executor classes with the @handler decorator.

Usage:
    uv run python examples/07_workflows/basic_workflow.py
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

from agent_framework import (
    Executor,
    WorkflowBuilder,
    WorkflowContext,
    handler,
)


@dataclass
class ParsedInput:
    """Structured representation of raw input."""

    original: str
    words: list[str]
    word_count: int


@dataclass
class ProcessedOutput:
    """Final processed result."""

    original: str
    summary: str
    word_count: int
    uppercase: str


class InputParser(Executor):
    """Parses raw string input into structured data."""

    @handler
    async def parse(self, raw_input: str, ctx: WorkflowContext[ParsedInput]) -> None:
        """Parse the raw input string."""
        words = raw_input.strip().split()
        parsed = ParsedInput(
            original=raw_input,
            words=words,
            word_count=len(words),
        )
        await ctx.send_message(parsed)


class TextProcessor(Executor):
    """Processes parsed input and produces final output."""

    @handler
    async def process(self, parsed: ParsedInput, ctx: WorkflowContext[ProcessedOutput]) -> None:
        """Transform parsed input into a processed output."""
        result = ProcessedOutput(
            original=parsed.original,
            summary=f"Text with {parsed.word_count} words",
            word_count=parsed.word_count,
            uppercase=parsed.original.upper(),
        )
        await ctx.yield_output(result)


async def main() -> None:
    # Build a simple linear workflow: InputParser -> TextProcessor
    parser = InputParser(id="parser")
    processor = TextProcessor(id="processor")

    workflow = (
        WorkflowBuilder(start_executor=parser)
        .add_edge(parser, processor)
        .build()
    )

    # Run the workflow
    result = await workflow.run("Hello world from the Agent Framework workflows!")

    output = result.get_outputs()[0]

    print("=== Basic Linear Workflow ===")
    print(f"Input:      {output.original}")
    print(f"Summary:    {output.summary}")
    print(f"Word count: {output.word_count}")
    print(f"Uppercase:  {output.uppercase}")


if __name__ == "__main__":
    asyncio.run(main())
