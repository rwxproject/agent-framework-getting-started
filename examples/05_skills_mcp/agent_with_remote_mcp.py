"""Example: Agent with remote MCP tools + skills discovery.

Connects to a remote MCP server running at http://localhost:8000/mcp,
discovers both tools and skill resources, creates an agent that uses
both, and runs a sample conversation.

Prerequisites:
    Start the MCP server first:
        cd /path/to/mcp-framework-getting-started
        uv run python server.py

Usage:
    uv run python examples/05_skills_mcp/agent_with_remote_mcp.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from taskflow.config import create_client
from taskflow.mcp import MCPSkillsClient
from taskflow.middleware import MCPSkillsChatMiddleware

load_dotenv()


async def main() -> None:
    # 1. Connect to remote MCP server and discover tools + skills
    print("Connecting to MCP server at http://localhost:8000/mcp ...")
    mcp_client = MCPSkillsClient("http://localhost:8000/mcp")
    result = await mcp_client.discover()

    print(f"Discovered {len(result.tools)} tool endpoint(s)")
    print(f"Discovered {len(result.skills)} skill(s): {list(result.skills.keys())}")
    print()

    # 2. Create agent with MCP tools + skill context via middleware
    llm_client = create_client()
    agent = llm_client.as_agent(
        name="task-agent",
        instructions=(
            "You are a task management assistant with access to remote task tools "
            "and domain expertise loaded from MCP skill resources."
        ),
        tools=result.tools,
        middleware=[MCPSkillsChatMiddleware(result.skills)],
    )

    session = agent.create_session()

    # 3. Run a conversation showing tools + skill context
    prompts = [
        "Create a task called 'Review PR #42' with priority P1 and assign it to alice.",
        "Create another task: 'Write unit tests' with P2 priority.",
        "List all open tasks.",
        "What are the task management best practices you know about?",
    ]

    for prompt in prompts:
        print(f"User: {prompt}")
        response = await agent.run(prompt, session=session)
        print(f"Agent: {response}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
