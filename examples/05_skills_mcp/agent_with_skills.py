"""Phase 5 — Agent enhanced with skills from SKILL.md files.

Demonstrates ``FileAgentSkillsProvider`` which loads structured skill
definitions and injects them as agent context.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from dotenv import load_dotenv

from agent_framework import Agent, FileAgentSkillsProvider

from taskflow.config import create_client

load_dotenv()

# Path to our skills directory (contains task-management/SKILL.md)
SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "src" / "taskflow" / "skills"

INSTRUCTIONS = """\
You are a task-management assistant. Use the skills provided to give
expert advice on organising and prioritising work.
"""


async def main() -> None:
    """Create an agent with skill-based context and ask for advice."""
    client = create_client()

    # FileAgentSkillsProvider scans directories for SKILL.md files
    skills_provider = FileAgentSkillsProvider(
        skill_paths=[str(SKILLS_DIR / "task-management")],
    )

    agent = Agent(
        client=client,
        name="skilled-task-assistant",
        instructions=INSTRUCTIONS,
        context_providers=[skills_provider],
    )

    session = agent.create_session()

    # The agent now has task-management skill context
    print("--- Skill-enhanced response ---")
    result = await agent.run(
        "I have 15 tasks in my backlog and no idea where to start. "
        "Help me prioritise them using a structured approach.",
        session=session,
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
