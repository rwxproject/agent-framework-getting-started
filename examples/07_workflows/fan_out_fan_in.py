"""Fan-out / fan-in workflow — parallel processing with aggregation.

Demonstrates FanOutEdgeGroup and FanInEdgeGroup for running multiple
executors in parallel and then aggregating their results.

Usage:
    uv run python examples/07_workflows/fan_out_fan_in.py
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
class AnalysisRequest:
    """Request to analyze text from multiple perspectives."""

    text: str


@dataclass
class PartialAnalysis:
    """A single analysis result from one perspective."""

    perspective: str
    result: str


@dataclass
class AggregatedAnalysis:
    """Combined analysis from all perspectives."""

    text: str
    analyses: list[PartialAnalysis]
    summary: str


class Dispatcher(Executor):
    """Dispatches the input text to multiple parallel analyzers."""

    @handler
    async def dispatch(self, text: str, ctx: WorkflowContext[AnalysisRequest]) -> None:
        """Send the text to all fan-out branches."""
        await ctx.send_message(AnalysisRequest(text=text))


class SentimentAnalyzer(Executor):
    """Analyzes sentiment of the input text."""

    @handler
    async def analyze(self, request: AnalysisRequest, ctx: WorkflowContext[PartialAnalysis]) -> None:
        """Perform sentiment analysis."""
        text_lower = request.text.lower()
        positive_words = {"good", "great", "excellent", "happy", "love", "amazing", "wonderful"}
        negative_words = {"bad", "terrible", "awful", "hate", "horrible", "poor", "worst"}

        words = set(text_lower.split())
        pos_count = len(words & positive_words)
        neg_count = len(words & negative_words)

        if pos_count > neg_count:
            sentiment = "positive"
        elif neg_count > pos_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        await ctx.send_message(PartialAnalysis(
            perspective="sentiment",
            result=f"Sentiment: {sentiment} (positive={pos_count}, negative={neg_count})",
        ))


class LengthAnalyzer(Executor):
    """Analyzes the length characteristics of the input text."""

    @handler
    async def analyze(self, request: AnalysisRequest, ctx: WorkflowContext[PartialAnalysis]) -> None:
        """Perform length analysis."""
        words = request.text.split()
        chars = len(request.text)
        avg_word_len = chars / len(words) if words else 0

        await ctx.send_message(PartialAnalysis(
            perspective="length",
            result=f"Words: {len(words)}, Characters: {chars}, Avg word length: {avg_word_len:.1f}",
        ))


class KeywordAnalyzer(Executor):
    """Extracts keywords from the input text."""

    @handler
    async def analyze(self, request: AnalysisRequest, ctx: WorkflowContext[PartialAnalysis]) -> None:
        """Perform keyword extraction."""
        # Simple keyword extraction: words longer than 4 characters
        words = request.text.split()
        keywords = [w.strip(".,!?;:") for w in words if len(w.strip(".,!?;:")) > 4]
        unique_keywords = sorted(set(keywords))

        await ctx.send_message(PartialAnalysis(
            perspective="keywords",
            result=f"Keywords: {', '.join(unique_keywords[:10])}",
        ))


class Aggregator(Executor):
    """Aggregates results from parallel analyzers into a single output."""

    @handler
    async def aggregate(
        self, analyses: list[PartialAnalysis], ctx: WorkflowContext[AggregatedAnalysis]
    ) -> None:
        """Combine all partial analyses into a final report."""
        summary_parts = [f"  - {a.perspective}: {a.result}" for a in analyses]
        summary = "Analysis complete:\n" + "\n".join(summary_parts)

        result = AggregatedAnalysis(
            text="(original text)",
            analyses=analyses,
            summary=summary,
        )
        await ctx.yield_output(result)


async def main() -> None:
    # Build executors
    dispatcher = Dispatcher(id="dispatcher")
    sentiment = SentimentAnalyzer(id="sentiment")
    length = LengthAnalyzer(id="length")
    keywords = KeywordAnalyzer(id="keywords")
    aggregator = Aggregator(id="aggregator")

    # Build fan-out / fan-in workflow
    workflow = (
        WorkflowBuilder(start_executor=dispatcher)
        .add_fan_out_edges(dispatcher, [sentiment, length, keywords])
        .add_fan_in_edges([sentiment, length, keywords], aggregator)
        .build()
    )

    # Run the workflow
    text = "The Agent Framework is an excellent tool for building amazing AI applications"
    result = await workflow.run(text)

    print("=== Fan-Out / Fan-In Workflow ===\n")
    print(f"Input: {text}\n")
    output = result.get_outputs()[0]
    print(output.summary)


if __name__ == "__main__":
    asyncio.run(main())
