# Phase 1: Hello Agent

Build your first AI agent with Microsoft Agent Framework.

## Core Concepts

### What is an Agent?

An `Agent` is the central abstraction in the framework. It wraps a chat client
(LLM provider) with instructions, tools, and middleware to create an interactive
AI assistant.

```python
from agent_framework import Agent

agent = Agent(
    client=client,
    name="my-agent",
    instructions="You are a helpful assistant.",
)
response = await agent.run("Hello!")
print(response.text)
```

### What is a BaseChatClient?

`BaseChatClient` is the provider-agnostic interface for LLM communication.
Each provider implements this interface:

| Provider | Client Class | Package |
|----------|-------------|---------|
| Azure AI Foundry | `AzureOpenAIResponsesClient` | `agent-framework-azure-ai` |
| Azure OpenAI | `AzureOpenAIChatClient` | `agent-framework-azure-ai` |
| OpenAI | `OpenAIChatClient` | `agent-framework-core` |
| Anthropic | `AnthropicClient` | `agent-framework-anthropic` |
| Ollama | `OllamaChatClient` | `agent-framework-ollama` |

### The `as_agent()` shortcut

Every `BaseChatClient` has an `as_agent()` convenience method:

```python
agent = client.as_agent(
    name="assistant",
    instructions="You are a helpful assistant.",
)
```

This is equivalent to `Agent(client=client, ...)`.

## Provider Setup

### Azure OpenAI

```bash
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com"
export AZURE_OPENAI_API_KEY="your-api-key-here"
export AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4o"
```

### Ollama (local)

```bash
ollama pull llama3.2
export OLLAMA_HOST="http://localhost:11434"
export OLLAMA_MODEL="llama3.2"
```

### LiteLLM proxy

```bash
export LITELLM_API_BASE="http://localhost:4000"
export LITELLM_API_KEY="sk-litellm"
export LITELLM_MODEL="gpt-4o"
```

## Code Walkthrough

### Single-shot response

```python
response = await agent.run("What should I work on today?")
print(response.text)
```

`agent.run()` returns an `AgentResponse` whose `.text` property contains the
model's reply.

### Streaming response

```python
stream = await agent.run("Plan my day.", stream=True)
async for chunk in stream:
    print(chunk.text, end="", flush=True)
```

With `stream=True`, `run()` returns a `ResponseStream` that yields
`AgentResponseUpdate` objects. Each update has a `.text` property with the
incremental content.

To get the assembled final response after streaming:

```python
final = await stream.get_final_response()
print(final.text)
```

### Using the config factory

The `create_client()` factory reads provider config from environment
variables and `taskflow.config.yaml`:

```python
from taskflow.config import create_client

client = create_client()           # default provider
client = create_client("ollama")   # specific provider
```

## Exercises

1. Run `hello_azure_foundry.py` or `hello_ollama.py` with your provider
2. Modify the instructions to make the agent respond in a different style
3. Try `hello_streaming.py` and observe how chunks arrive incrementally
4. Create a new example that uses `TaskAgent` from `taskflow.agents.task_agent`
