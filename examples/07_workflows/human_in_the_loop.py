"""Human-in-the-loop (HITL) workflow — approval-based processing.

Demonstrates how to build workflows that pause for human input.
Uses the approval workflow from taskflow.workflows.approval_flow.

In production, the framework's HITL mechanisms allow workflows to:
- Pause execution and request user input
- Resume after receiving human feedback
- Route based on approval/rejection decisions

Usage:
    uv run python examples/07_workflows/human_in_the_loop.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.workflows.approval_flow import create_approval_workflow


async def main() -> None:
    workflow = create_approval_workflow()

    # Test with various action types
    test_actions = [
        "Update project README",          # Low risk -> auto-approved
        "Deploy v2.0 to production",      # High risk -> requires review -> approved
        "Delete all staging databases",   # High risk -> requires review -> rejected
    ]

    print("=== Human-in-the-Loop Workflow ===\n")

    for action in test_actions:
        result = await workflow.run(action)
        output = result.get_outputs()[0]

        print(f"  Action:  {output.action}")
        print(f"  Status:  {output.status}")
        print(f"  Message: {output.message}")
        print()

    print("--- HITL Notes ---")
    print("In production, the HumanReviewer executor would use the")
    print("framework's HITL mechanisms to pause the workflow and")
    print("wait for actual human input before continuing.")
    print()
    print("Key patterns:")
    print("  - ctx.request_user_input()   — pause for human input")
    print("  - WorkflowEvent monitoring   — track HITL state")
    print("  - Resume after human review  — continue from checkpoint")


if __name__ == "__main__":
    asyncio.run(main())
