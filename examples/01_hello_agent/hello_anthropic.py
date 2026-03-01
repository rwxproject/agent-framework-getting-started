"""Hello Agent — Anthropic (direct or via Azure Foundry).

Demonstrates creating an agent using AnthropicClient.
Supports both direct Anthropic API and Azure-hosted Claude
(e.g. Azure Foundry Anthropic endpoint).

Required environment variables:
    ANTHROPIC_API_KEY   — Your Anthropic API key
    ANTHROPIC_MODEL     — Model ID (default: claude-sonnet-4-5-20250929)

Optional:
    ANTHROPIC_ENDPOINT  — Custom base URL for Azure-hosted Claude
                          (e.g. https://your-resource.services.ai.azure.com/anthropic/v1/messages)
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from anthropic import AsyncAnthropic

    from agent_framework_anthropic import AnthropicClient

    api_key = os.environ["ANTHROPIC_API_KEY"]
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
    endpoint = os.environ.get("ANTHROPIC_ENDPOINT")

    if endpoint:
        # Azure Foundry or custom endpoint — strip /v1/messages if present
        # (the SDK appends it automatically)
        base_url = endpoint.rstrip("/")
        for suffix in ["/v1/messages", "/v1"]:
            if base_url.endswith(suffix):
                base_url = base_url[: -len(suffix)]
                break
        anthropic_client = AsyncAnthropic(api_key=api_key, base_url=base_url)
        client = AnthropicClient(model_id=model, anthropic_client=anthropic_client)
    else:
        # Direct Anthropic API
        client = AnthropicClient(model_id=model, api_key=api_key)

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
