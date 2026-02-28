---
name: add-provider
description: Add a new LLM provider configuration (azure_foundry, openai, ollama, etc.)
---

# /add-provider

Add a new LLM provider to the project. Ask the user which provider to add if not specified.

## Supported Providers

- **azure_foundry** — Azure AI Foundry with Responses API
- **azure_openai** — Standalone Azure OpenAI
- **openai** — OpenAI direct
- **ollama** — Local Ollama models
- **anthropic** — Anthropic Claude
- **litellm** — LiteLLM proxy (OpenAI-compatible)

## Steps

1. Ask the user which provider they want to add (if not specified as an argument).

2. Add the provider section to `taskflow.config.yaml`:
   ```yaml
   providers:
     <provider_name>:
       type: <provider_type>
   ```

3. Add the required environment variables to `.env` (with placeholder values):
   - azure_foundry: `AZURE_AI_PROJECT_ENDPOINT`, `AZURE_OPENAI_RESPONSES_DEPLOYMENT_NAME`
   - azure_openai: `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT_NAME`
   - openai: `OPENAI_API_KEY`, `OPENAI_MODEL`
   - ollama: `OLLAMA_HOST`, `OLLAMA_MODEL`
   - anthropic: `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`
   - litellm: `LITELLM_API_BASE`, `LITELLM_API_KEY`, `LITELLM_MODEL`

4. If the provider requires an optional dependency, ensure it is installed:
   ```
   uv sync --extra <group>
   ```
   - azure_foundry/azure_openai: `uv sync --extra azure`
   - ollama: `uv sync --extra ollama`
   - anthropic: `uv sync --extra anthropic`

5. If the provider's client factory does not exist in `src/taskflow/config.py`, add it.

6. Verify the provider works:
   ```python
   uv run python -c "from taskflow.config import create_client; c = create_client('<provider>'); print(type(c))"
   ```

7. Optionally set as default provider in `taskflow.config.yaml`:
   ```yaml
   default_provider: <provider_name>
   ```
