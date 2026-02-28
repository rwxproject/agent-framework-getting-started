"""Approval workflow — demonstrates human-in-the-loop (HITL) patterns.

Creates an approval request, waits for human review, and routes based
on the approval decision.

Usage:
    from taskflow.workflows.approval_flow import create_approval_workflow

    workflow = create_approval_workflow()
    result = await workflow.run("Deploy v2.0 to production")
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
class ApprovalRequestData:
    """Data for an approval request."""

    request_id: str
    action: str
    requester: str
    details: str
    requires_approval: bool


@dataclass
class ReviewDecision:
    """Decision from a human reviewer."""

    request_id: str
    action: str
    approved: bool
    reviewer: str
    comments: str


@dataclass
class ApprovalResult:
    """Final result of the approval workflow."""

    request_id: str
    action: str
    status: str  # "approved", "rejected", "auto-approved"
    message: str


class ApprovalRequest(Executor):
    """Creates an approval request from incoming action text.

    Determines whether the action requires human approval based on
    risk keywords and generates a structured request.
    """

    _counter: int = 0

    @handler
    async def create_request(
        self, action_text: str, ctx: WorkflowContext[ApprovalRequestData]
    ) -> None:
        """Create an approval request for the given action."""
        ApprovalRequest._counter += 1
        request_id = f"REQ-{ApprovalRequest._counter:04d}"

        # Determine if approval is required based on risk assessment
        high_risk_keywords = ["deploy", "delete", "production", "migrate", "rollback"]
        requires_approval = any(kw in action_text.lower() for kw in high_risk_keywords)

        request = ApprovalRequestData(
            request_id=request_id,
            action=action_text,
            requester="system",
            details=f"Automated request for: {action_text}",
            requires_approval=requires_approval,
        )
        await ctx.send_message(request)


class HumanReviewer(Executor):
    """Simulates a human-in-the-loop review step.

    In a real workflow this would pause execution and wait for
    human input via the framework's HITL mechanisms. For demonstration
    purposes this executor auto-approves or auto-rejects based on
    simple heuristics.
    """

    @handler
    async def review(
        self, request: ApprovalRequestData, ctx: WorkflowContext[ReviewDecision]
    ) -> None:
        """Review the approval request.

        In production, this would use ctx.request_user_input() or
        similar HITL mechanism to pause and wait for human review.
        """
        if not request.requires_approval:
            # Auto-approve low-risk actions
            decision = ReviewDecision(
                request_id=request.request_id,
                action=request.action,
                approved=True,
                reviewer="auto-approver",
                comments="Low-risk action — auto-approved.",
            )
        else:
            # Simulate human review (in production, this would be a HITL pause)
            # For demonstration, approve actions that don't contain "delete"
            approved = "delete" not in request.action.lower()
            decision = ReviewDecision(
                request_id=request.request_id,
                action=request.action,
                approved=approved,
                reviewer="human-reviewer",
                comments="Reviewed and approved." if approved else "Rejected: deletion requires manual execution.",
            )
        await ctx.send_message(decision)


class ApprovedHandler(Executor):
    """Handles approved actions."""

    @handler
    async def handle_approved(
        self, decision: ReviewDecision, ctx: WorkflowContext[ApprovalResult]
    ) -> None:
        """Process an approved action."""
        status = "auto-approved" if decision.reviewer == "auto-approver" else "approved"
        result = ApprovalResult(
            request_id=decision.request_id,
            action=decision.action,
            status=status,
            message=f"Action '{decision.action}' has been {status}. Proceeding with execution.",
        )
        await ctx.yield_output(result)


class RejectedHandler(Executor):
    """Handles rejected actions."""

    @handler
    async def handle_rejected(
        self, decision: ReviewDecision, ctx: WorkflowContext[ApprovalResult]
    ) -> None:
        """Process a rejected action."""
        result = ApprovalResult(
            request_id=decision.request_id,
            action=decision.action,
            status="rejected",
            message=f"Action '{decision.action}' was rejected. Reason: {decision.comments}",
        )
        await ctx.yield_output(result)


def create_approval_workflow() -> Any:
    """Create and return the approval workflow.

    The workflow follows this pattern:
        ApprovalRequest -> HumanReviewer --(switch)--> ApprovedHandler
                                                  |--> RejectedHandler

    Returns:
        A configured Workflow instance ready to run.
    """
    request_creator = ApprovalRequest(id="request-creator")
    reviewer = HumanReviewer(id="human-reviewer")
    approved_handler = ApprovedHandler(id="approved-handler")
    rejected_handler = RejectedHandler(id="rejected-handler")

    workflow = (
        WorkflowBuilder(start_executor=request_creator)
        .add_edge(request_creator, reviewer)
        .add_switch_case_edge_group(
            reviewer,
            [
                Case(lambda msg: getattr(msg, "approved", False), approved_handler),
                Default(rejected_handler),
            ],
        )
        .build()
    )

    return workflow
