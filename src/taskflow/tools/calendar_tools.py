"""Calendar tools for the TaskFlow agent.

Provides mock calendar event retrieval for demonstration purposes.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Annotated

from pydantic import Field

from agent_framework import tool

from taskflow.models import CalendarEvent

# ---------------------------------------------------------------------------
# Mock calendar data
# ---------------------------------------------------------------------------

_MOCK_EVENTS = [
    CalendarEvent(
        id="evt-001",
        title="Sprint Planning",
        start_time=datetime.now().replace(hour=9, minute=0, second=0),
        end_time=datetime.now().replace(hour=10, minute=0, second=0),
        description="Plan sprint backlog items",
        attendees=["alice", "bob", "carol"],
    ),
    CalendarEvent(
        id="evt-002",
        title="Design Review",
        start_time=datetime.now().replace(hour=14, minute=0, second=0),
        end_time=datetime.now().replace(hour=15, minute=0, second=0),
        description="Review UI mockups for the new dashboard",
        attendees=["alice", "dave"],
    ),
    CalendarEvent(
        id="evt-003",
        title="Team Standup",
        start_time=(datetime.now() + timedelta(days=1)).replace(hour=9, minute=30, second=0),
        end_time=(datetime.now() + timedelta(days=1)).replace(hour=9, minute=45, second=0),
        description="Daily standup meeting",
        attendees=["alice", "bob", "carol", "dave"],
    ),
]


@tool
def get_calendar_events(
    start_date: Annotated[str, Field(description="Start date in YYYY-MM-DD format")],
    end_date: Annotated[str, Field(description="End date in YYYY-MM-DD format")],
) -> str:
    """Get calendar events within a date range."""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
    except ValueError:
        return "Invalid date format. Please use YYYY-MM-DD."

    matching = [
        e for e in _MOCK_EVENTS
        if start <= e.start_time <= end
    ]

    if not matching:
        return f"No events found between {start_date} and {end_date}."

    lines = []
    for e in matching:
        time_str = e.start_time.strftime("%Y-%m-%d %H:%M")
        attendee_str = ", ".join(e.attendees) if e.attendees else "none"
        lines.append(f"- [{e.id}] {e.title} at {time_str} (attendees: {attendee_str})")
    return "\n".join(lines)
