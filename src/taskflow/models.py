"""Pydantic models for the TaskFlow reference project.

These models evolve through phases:
  - Phase 2: Task, Project (CRUD operations)
  - Phase 4+: Extended with session/memory fields
  - Phase 6+: Used across multi-agent orchestrations
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    """Status of a task."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


class TaskPriority(str, Enum):
    """Priority level for a task."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Task(BaseModel):
    """A task in the TaskFlow system."""

    id: str = Field(description="Unique task identifier")
    title: str = Field(description="Short title describing the task")
    description: str = Field(default="", description="Detailed task description")
    status: TaskStatus = Field(default=TaskStatus.TODO, description="Current task status")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority level")
    assignee: str | None = Field(default=None, description="Person assigned to the task")
    project_id: str | None = Field(default=None, description="Parent project ID")
    tags: list[str] = Field(default_factory=list, description="Tags for categorization")
    due_date: datetime | None = Field(default=None, description="Due date for the task")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class Project(BaseModel):
    """A project containing related tasks."""

    id: str = Field(description="Unique project identifier")
    name: str = Field(description="Project name")
    description: str = Field(default="", description="Project description")
    owner: str | None = Field(default=None, description="Project owner")
    tags: list[str] = Field(default_factory=list, description="Project tags")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")


class CalendarEvent(BaseModel):
    """A calendar event."""

    id: str = Field(description="Event identifier")
    title: str = Field(description="Event title")
    start_time: datetime = Field(description="Event start time")
    end_time: datetime = Field(description="Event end time")
    description: str = Field(default="", description="Event description")
    attendees: list[str] = Field(default_factory=list, description="List of attendees")


class TaskCreateRequest(BaseModel):
    """Request to create a new task."""

    title: str = Field(description="Short title describing the task")
    description: str = Field(default="", description="Detailed task description")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority level")
    assignee: str | None = Field(default=None, description="Person assigned to the task")
    project_id: str | None = Field(default=None, description="Parent project ID")
    tags: list[str] = Field(default_factory=list, description="Tags for categorization")
    due_date: datetime | None = Field(default=None, description="Due date for the task")


class TaskUpdateRequest(BaseModel):
    """Request to update an existing task."""

    title: str | None = Field(default=None, description="New title")
    description: str | None = Field(default=None, description="New description")
    status: TaskStatus | None = Field(default=None, description="New status")
    priority: TaskPriority | None = Field(default=None, description="New priority")
    assignee: str | None = Field(default=None, description="New assignee")
    tags: list[str] | None = Field(default=None, description="New tags")
    due_date: datetime | None = Field(default=None, description="New due date")
