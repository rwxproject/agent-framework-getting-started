"""Provider-agnostic client factory for TaskFlow.

Wraps agent_framework settings with a two-level config hierarchy:
  1. Project-level: taskflow.config.yaml + .env
  2. User-level: ~/.taskflow/config.yaml

Usage:
    from taskflow.config import create_client, get_config

    client = create_client()           # uses default provider
    client = create_client("ollama")   # explicit provider
    agent = client.as_agent(name="my-agent", instructions="...")
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from agent_framework import BaseChatClient

# Load .env from project root
_project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(_project_root / ".env")

# Default config
_DEFAULT_CONFIG: dict[str, Any] = {
    "default_provider": "azure_foundry",
    "providers": {},
    "agent": {"approval_mode": "never_require", "max_turns": 10},
    "workflow": {"checkpoint_storage": "file", "checkpoint_dir": ".taskflow/checkpoints", "hitl_timeout": 300},
    "mcp_servers": {},
}


def _load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file, returning empty dict if not found."""
    if path.exists():
        with open(path) as f:
            return yaml.safe_load(f) or {}
    return {}


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def get_config() -> dict[str, Any]:
    """Load merged configuration from defaults, user config, and project config."""
    user_config = _load_yaml(Path.home() / ".taskflow" / "config.yaml")
    project_config = _load_yaml(_project_root / "taskflow.config.yaml")

    config = _deep_merge(_DEFAULT_CONFIG, user_config)
    config = _deep_merge(config, project_config)
    return config


def create_client(provider: str | None = None, **kwargs: Any) -> BaseChatClient:
    """Create a chat client for the specified provider.

    Args:
        provider: Provider name. If None, uses default_provider from config.
        **kwargs: Additional kwargs passed to the client constructor.

    Returns:
        A BaseChatClient instance for the chosen provider.

    Raises:
        ValueError: If the provider is unknown or misconfigured.
    """
    config = get_config()
    provider = provider or config["default_provider"]

    if provider == "azure_foundry":
        return _create_azure_foundry_client(**kwargs)
    elif provider == "azure_openai":
        return _create_azure_openai_client(**kwargs)
    elif provider == "openai":
        return _create_openai_client(**kwargs)
    elif provider == "ollama":
        return _create_ollama_client(**kwargs)
    elif provider == "anthropic":
        return _create_anthropic_client(**kwargs)
    elif provider == "litellm":
        return _create_litellm_client(**kwargs)
    else:
        raise ValueError(
            f"Unknown provider: {provider!r}. "
            f"Supported: azure_foundry, azure_openai, openai, anthropic, ollama, litellm"
        )


def _create_azure_foundry_client(**kwargs: Any) -> BaseChatClient:
    """Create an Azure OpenAI Responses API client with API key.

    Uses endpoint + API key (no project client or credential needed).

    Env vars:
      AZURE_OPENAI_ENDPOINT  — e.g. https://your-resource.openai.azure.com
      AZURE_OPENAI_API_KEY   — your API key
      AZURE_OPENAI_DEPLOYMENT_NAME — deployment (default: gpt-4o)
      AZURE_OPENAI_API_VERSION — API version (default: 2025-03-01-preview)
    """
    from agent_framework import SecretString
    from agent_framework.azure import AzureOpenAIResponsesClient

    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-03-01-preview")

    if not endpoint:
        raise ValueError("AZURE_OPENAI_ENDPOINT must be set (e.g. https://your-resource.openai.azure.com)")
    if not api_key:
        raise ValueError("AZURE_OPENAI_API_KEY must be set")

    return AzureOpenAIResponsesClient(
        endpoint=endpoint,
        api_key=SecretString(api_key),
        deployment_name=deployment,
        api_version=api_version,
        **kwargs,
    )


def _create_azure_openai_client(**kwargs: Any) -> BaseChatClient:
    """Create an Azure OpenAI Chat Completions client with API key.

    Same env vars as azure_foundry but uses the Chat Completions API
    instead of the Responses API.
    """
    from agent_framework import SecretString
    from agent_framework.azure import AzureOpenAIChatClient

    endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-03-01-preview")

    if not endpoint:
        raise ValueError("AZURE_OPENAI_ENDPOINT must be set (e.g. https://your-resource.openai.azure.com)")
    if not api_key:
        raise ValueError("AZURE_OPENAI_API_KEY must be set")

    return AzureOpenAIChatClient(
        endpoint=endpoint,
        api_key=SecretString(api_key),
        deployment_name=deployment,
        api_version=api_version,
        **kwargs,
    )


def _create_openai_client(**kwargs: Any) -> BaseChatClient:
    """Create an OpenAI client."""
    from agent_framework import SecretString
    from agent_framework.openai import OpenAIChatClient

    api_key = os.environ.get("OPENAI_API_KEY")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o")

    if not api_key:
        raise ValueError("OPENAI_API_KEY must be set for openai provider")

    return OpenAIChatClient(model_id=model, api_key=SecretString(api_key), **kwargs)


def _create_ollama_client(**kwargs: Any) -> BaseChatClient:
    """Create an Ollama client for local models."""
    from agent_framework_ollama import OllamaChatClient

    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    model = os.environ.get("OLLAMA_MODEL", "llama3.2")

    return OllamaChatClient(host=host, model_id=model, **kwargs)


def _create_anthropic_client(**kwargs: Any) -> BaseChatClient:
    """Create an Anthropic client.

    Supports both direct Anthropic API and Azure-hosted Anthropic (Claude via Azure Foundry).
    If ANTHROPIC_ENDPOINT is set, it's used as a custom base_url (e.g. Azure Foundry Anthropic endpoint).

    Env vars:
      ANTHROPIC_API_KEY   — API key (required)
      ANTHROPIC_MODEL     — model ID (default: claude-sonnet-4-5-20250929)
      ANTHROPIC_ENDPOINT  — custom base URL (optional, for Azure-hosted Claude)
    """
    from anthropic import AsyncAnthropic

    from agent_framework_anthropic import AnthropicClient

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5-20250929")
    endpoint = os.environ.get("ANTHROPIC_ENDPOINT")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY must be set for anthropic provider")

    if endpoint:
        # The Anthropic SDK appends /v1/messages itself, so base_url should
        # NOT include that suffix. Strip it if the user provided the full URL.
        base_url = endpoint.rstrip("/")
        for suffix in ["/v1/messages", "/v1"]:
            if base_url.endswith(suffix):
                base_url = base_url[: -len(suffix)]
                break
        anthropic_client = AsyncAnthropic(api_key=api_key, base_url=base_url)
        return AnthropicClient(model_id=model, anthropic_client=anthropic_client, **kwargs)

    return AnthropicClient(model_id=model, api_key=api_key, **kwargs)


def _create_litellm_client(**kwargs: Any) -> BaseChatClient:
    """Create a LiteLLM proxy client (uses OpenAI-compatible API)."""
    from agent_framework import SecretString
    from agent_framework.openai import OpenAIChatClient

    api_base = os.environ.get("LITELLM_API_BASE", "http://localhost:4000")
    api_key = os.environ.get("LITELLM_API_KEY", "sk-litellm")
    model = os.environ.get("LITELLM_MODEL", "gpt-4o")

    return OpenAIChatClient(
        model_id=model,
        api_key=SecretString(api_key),
        endpoint=api_base,
        **kwargs,
    )
