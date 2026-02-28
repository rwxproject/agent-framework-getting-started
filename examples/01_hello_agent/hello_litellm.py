"""Hello Agent — LiteLLM proxy (OpenAI-compatible).

Demonstrates creating an agent that talks to a LiteLLM proxy server,
which can route to any backend (OpenAI, Anthropic, local models, etc.).

Required environment variables (all have defaults):
    LITELLM_API_BASE — Proxy URL (default: http://localhost:4000)
    LITELLM_API_KEY  — API key (default: sk-litellm)
    LITELLM_MODEL    — Model name (default: gpt-4o)
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from agent_framework import SecretString
    from agent_framework.openai import OpenAIChatClient

    api_base = os.environ.get("LITELLM_API_BASE", "http://localhost:4000")
    api_key = os.environ.get("LITELLM_API_KEY", "sk-litellm")
    model = os.environ.get("LITELLM_MODEL", "gpt-4o")

    client = OpenAIChatClient(
        model_id=model,
        api_key=SecretString(api_key),
        endpoint=api_base,
    )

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
