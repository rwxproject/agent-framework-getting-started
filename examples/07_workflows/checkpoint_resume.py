"""Checkpoint and resume workflow — persistence across failures.

Demonstrates FileCheckpointStorage for saving workflow state,
enabling resume after crashes or deliberate pauses.

Usage:
    uv run python examples/07_workflows/checkpoint_resume.py
"""

from __future__ import annotations

import asyncio
import shutil
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from agent_framework import (
    Executor,
    FileCheckpointStorage,
    WorkflowBuilder,
    WorkflowContext,
    handler,
)

CHECKPOINT_DIR = Path(".taskflow/checkpoints/example")


@dataclass
class StepResult:
    """Result from a processing step."""

    step: int
    data: str


class Step1(Executor):
    """First processing step."""

    @handler
    async def process(self, input_text: str, ctx: WorkflowContext[StepResult]) -> None:
        """Process step 1: normalize input."""
        result = StepResult(step=1, data=input_text.strip().lower())
        print(f"  Step 1 completed: normalized to '{result.data}'")
        await ctx.send_message(result)


class Step2(Executor):
    """Second processing step."""

    @handler
    async def process(self, prev: StepResult, ctx: WorkflowContext[StepResult]) -> None:
        """Process step 2: transform data."""
        result = StepResult(step=2, data=prev.data.replace(" ", "_"))
        print(f"  Step 2 completed: transformed to '{result.data}'")
        await ctx.send_message(result)


class Step3(Executor):
    """Third processing step — produces final output."""

    @handler
    async def process(self, prev: StepResult, ctx: WorkflowContext[StepResult]) -> None:
        """Process step 3: finalize."""
        result = StepResult(step=3, data=f"DONE:{prev.data}")
        print(f"  Step 3 completed: finalized to '{result.data}'")
        await ctx.yield_output(result)


async def main() -> None:
    # Set up checkpoint storage
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    checkpoint_storage = FileCheckpointStorage(str(CHECKPOINT_DIR))

    # Build a linear workflow with checkpointing
    step1 = Step1(id="step-1")
    step2 = Step2(id="step-2")
    step3 = Step3(id="step-3")

    workflow = (
        WorkflowBuilder(start_executor=step1)
        .add_edge(step1, step2)
        .add_edge(step2, step3)
        .set_checkpoint_storage(checkpoint_storage)
        .build()
    )

    print("=== Checkpoint & Resume Workflow ===\n")

    # Run the workflow
    print("Running workflow...")
    result = await workflow.run("Hello Agent Framework World")
    output = result.get_outputs()[0]
    print(f"\nFinal result: {output.data}")

    print(f"\nCheckpoints stored in: {CHECKPOINT_DIR.resolve()}")
    print("\nIn production, checkpointing enables:")
    print("  - Resume after process crashes")
    print("  - Skip already-completed steps on retry")
    print("  - Audit trail of workflow execution")
    print("  - Long-running workflows that survive restarts")

    # Clean up checkpoint directory
    shutil.rmtree(CHECKPOINT_DIR, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
