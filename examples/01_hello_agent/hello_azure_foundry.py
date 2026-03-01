"""Hello Agent — Azure OpenAI (Responses API).

Demonstrates creating an agent using AzureOpenAIResponsesClient
with endpoint + API key. Shows both single-shot and streaming usage.

Required environment variables:
    AZURE_OPENAI_ENDPOINT        — Your Azure OpenAI endpoint
    AZURE_OPENAI_API_KEY         — Your API key
    AZURE_OPENAI_DEPLOYMENT_NAME — Deployment name (default: gpt-4o)
"""

from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

load_dotenv()


async def main() -> None:
    from agent_framework import SecretString
    from agent_framework.azure import AzureOpenAIResponsesClient

    endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
    api_key = os.environ["AZURE_OPENAI_API_KEY"]
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")

    client = AzureOpenAIResponsesClient(
        endpoint=endpoint,
        api_key=SecretString(api_key),
        deployment_name=deployment,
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
