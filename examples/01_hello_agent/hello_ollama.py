"""Hello Agent — Ollama (local models).

Demonstrates creating an agent backed by a local Ollama instance.

Required environment variables (all have defaults):
    OLLAMA_HOST  — Ollama server URL (default: http://localhost:11434)
    OLLAMA_MODEL — Model to use (default: llama3.2)
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from agent_framework_ollama import OllamaChatClient

    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    model = os.environ.get("OLLAMA_MODEL", "llama3.2")

    client = OllamaChatClient(host=host, model_id=model)

    agent = client.as_agent(
        name="task-agent",
        instructions="You are a helpful task management assistant. Be concise.",
    )

    # --- Single-shot response ---
    print("=== Single-shot ===")
    response = await agent.run("What are 3 tips for managing a to-do list?")
    print(response.text)

    # --- Streaming response ---
    print("\n=== Streaming ===")
    stream = await agent.run("Give me a quick daily planning template.", stream=True)
    async for chunk in stream:
        print(chunk.text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
