"""Hello Agent — Streaming with any provider.

Demonstrates the streaming pattern using the provider-agnostic
``create_client()`` factory. Shows how to iterate over
``AgentResponseUpdate`` chunks and obtain the final ``AgentResponse``.

Configure your provider via environment variables or taskflow.config.yaml.
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from taskflow.config import create_client

    client = create_client()

    agent = client.as_agent(
        name="task-agent",
        instructions="You are a helpful task management assistant. Be concise.",
    )

    # --- Stream and print each chunk ---
    print("=== Streaming chunks ===")
    stream = await agent.run(
        "List 5 common task management mistakes and how to avoid them.",
        stream=True,
    )

    async for chunk in stream:
        # Each chunk is an AgentResponseUpdate with a .text property
        print(chunk.text, end="", flush=True)
    print()

    # --- Get the final assembled response from the stream ---
    final_response = await stream.get_final_response()
    print(f"\n=== Final response length: {len(final_response.text)} characters ===")


if __name__ == "__main__":
    asyncio.run(main())
