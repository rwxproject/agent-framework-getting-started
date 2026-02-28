"""Tests for Phase 7: Workflows.

Tests workflow construction, executor configuration, and edge setup
for task processing and approval workflows.
"""

from __future__ import annotations

import pytest

from taskflow.workflows.approval_flow import (
    ApprovalRequest,
    ApprovalRequestData,
    ApprovedHandler,
    HumanReviewer,
    RejectedHandler,
    ReviewDecision,
    create_approval_workflow,
)
from taskflow.workflows.task_processing import (
    BugProcessor,
    DefaultProcessor,
    FeatureProcessor,
    TaskClassification,
    TaskClassifier,
    TaskNotifier,
    TaskRouter,
    create_task_processing_workflow,
)


class TestTaskClassification:
    """Tests for task classification data structure."""

    def test_classification_creation(self) -> None:
        classification = TaskClassification(
            task_text="Fix login bug",
            category="bug",
            priority="high",
            estimated_effort="medium",
        )
        assert classification.category == "bug"
        assert classification.priority == "high"
        assert classification.task_text == "Fix login bug"

    def test_classification_fields(self) -> None:
        classification = TaskClassification(
            task_text="Add feature",
            category="feature",
            priority="medium",
            estimated_effort="large",
        )
        assert classification.estimated_effort == "large"


class TestTaskProcessingWorkflow:
    """Tests for the task processing workflow."""

    def test_create_workflow_returns_workflow(self) -> None:
        workflow = create_task_processing_workflow()
        assert workflow is not None

    def test_classifier_instantiation(self) -> None:
        classifier = TaskClassifier(id="test-classifier")
        assert classifier is not None

    def test_router_instantiation(self) -> None:
        router = TaskRouter(id="test-router")
        assert router is not None

    def test_bug_processor_instantiation(self) -> None:
        processor = BugProcessor(id="test-bug")
        assert processor is not None

    def test_feature_processor_instantiation(self) -> None:
        processor = FeatureProcessor(id="test-feature")
        assert processor is not None

    def test_default_processor_instantiation(self) -> None:
        processor = DefaultProcessor(id="test-default")
        assert processor is not None

    def test_notifier_instantiation(self) -> None:
        notifier = TaskNotifier(id="test-notifier")
        assert notifier is not None


class TestApprovalWorkflow:
    """Tests for the approval workflow."""

    def test_create_workflow_returns_workflow(self) -> None:
        workflow = create_approval_workflow()
        assert workflow is not None

    def test_approval_request_data(self) -> None:
        request = ApprovalRequestData(
            request_id="REQ-0001",
            action="Deploy to production",
            requester="test-user",
            details="Test deployment",
            requires_approval=True,
        )
        assert request.requires_approval is True
        assert request.request_id == "REQ-0001"

    def test_review_decision_approved(self) -> None:
        decision = ReviewDecision(
            request_id="REQ-0001",
            action="Update README",
            approved=True,
            reviewer="admin",
            comments="Looks good",
        )
        assert decision.approved is True

    def test_review_decision_rejected(self) -> None:
        decision = ReviewDecision(
            request_id="REQ-0002",
            action="Delete databases",
            approved=False,
            reviewer="admin",
            comments="Too risky",
        )
        assert decision.approved is False

    def test_approval_request_instantiation(self) -> None:
        executor = ApprovalRequest(id="test-request")
        assert executor is not None

    def test_human_reviewer_instantiation(self) -> None:
        executor = HumanReviewer(id="test-reviewer")
        assert executor is not None

    def test_approved_handler_instantiation(self) -> None:
        executor = ApprovedHandler(id="test-approved")
        assert executor is not None

    def test_rejected_handler_instantiation(self) -> None:
        executor = RejectedHandler(id="test-rejected")
        assert executor is not None
