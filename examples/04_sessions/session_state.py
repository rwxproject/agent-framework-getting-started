"""Phase 4 — Direct session state access and custom state types.

Demonstrates ``session.state`` manipulation and ``register_state_type``
for typed state management.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field

from dotenv import load_dotenv

from agent_framework import Agent, register_state_type

from taskflow.config import create_client

load_dotenv()


@dataclass
class ConversationMetrics:
    """Custom state type that tracks conversation statistics."""

    turn_count: int = 0
    topics_discussed: list[str] = field(default_factory=list)
    total_tokens_approx: int = 0


# Register the custom type so it can be stored in session state
register_state_type("conversation_metrics", ConversationMetrics)

INSTRUCTIONS = """\
You are a task-management assistant. After each response, briefly
summarize the main topic of the user's request in 2-3 words.
Format: [Topic: <topic>]
"""


async def main() -> None:
    """Show state evolution across multiple turns."""
    client = create_client()

    agent = Agent(
        client=client,
        name="task-assistant",
        instructions=INSTRUCTIONS,
    )

    session = agent.create_session()

    # Initialize custom state
    metrics = ConversationMetrics()

    conversations = [
        "Help me plan a product launch for next quarter.",
        "What tools do you recommend for project tracking?",
        "Summarize everything we discussed so far.",
    ]

    for i, message in enumerate(conversations, 1):
        print(f"--- Turn {i} ---")
        print(f"User: {message}")

        result = await agent.run(message, session=session)
        print(f"Agent: {result}\n")

        # Update metrics after each turn
        metrics.turn_count = i
        metrics.topics_discussed.append(f"turn_{i}")
        metrics.total_tokens_approx += len(str(result).split())

        # Store in session state
        session.state["conversation_metrics"] = metrics

    # Inspect final state
    print("=== Session State Summary ===")
    final_metrics = session.state.get("conversation_metrics")
    if final_metrics:
        print(f"  Turns: {final_metrics.turn_count}")
        print(f"  Topics: {final_metrics.topics_discussed}")
        print(f"  Approx tokens: {final_metrics.total_tokens_approx}")

    print(f"\nFull state keys: {list(session.state.keys())}")


if __name__ == "__main__":
    asyncio.run(main())
