# Appendix: Provider Comparison

Feature matrix comparing supported LLM providers in the Agent Framework.

## Provider Overview

| Provider | Package | Auth | Local | Best For |
|----------|---------|------|-------|----------|
| Azure AI Foundry | `agent-framework-azure-ai` | Azure CLI / Managed Identity | No | Production workloads |
| Azure OpenAI | `agent-framework-azure-ai` | API Key / Azure CLI | No | Enterprise with existing Azure OpenAI |
| OpenAI | `agent-framework-core` | API Key | No | Quick prototyping |
| Ollama | `agent-framework-ollama` | None | Yes | Local development |
| LiteLLM | `agent-framework-core` | Varies | Proxy | Multi-provider routing |

## Feature Matrix

| Feature | Azure Foundry | Azure OpenAI | OpenAI | Ollama | LiteLLM |
|---------|:---:|:---:|:---:|:---:|:---:|
| Chat completions | Yes | Yes | Yes | Yes | Yes |
| Streaming | Yes | Yes | Yes | Yes | Yes |
| Tool calling | Yes | Yes | Yes | Partial | Varies |
| Responses API | Yes | No | Yes | No | No |
| Managed identity | Yes | Yes | No | N/A | No |
| Local execution | No | No | No | Yes | Proxy |
| A2A support | Yes | Yes | Yes | Yes | Yes |
| Workflows | Yes | Yes | Yes | Yes | Yes |

## When to Use Each Provider

### Azure AI Foundry (Recommended for Production)
- Full Azure ecosystem integration
- Managed identity and RBAC
- Responses API with built-in tools (Bing, file search)
- Enterprise compliance and data residency
- Best choice for production deployments

### Azure OpenAI
- Existing Azure OpenAI resources
- API key or Azure AD authentication
- Chat Completions API
- Good for teams migrating from direct Azure OpenAI usage

### OpenAI
- Quick prototyping and experimentation
- Access to latest models immediately
- Simple API key authentication
- Good for individual developers and startups

### Ollama (Recommended for Local Development)
- Zero cloud costs during development
- No internet dependency
- Fast iteration cycles
- Privacy-sensitive workloads
- Good for testing without cloud credentials

### LiteLLM
- Multi-provider routing and fallback
- Unified API across providers
- Cost optimization (route to cheapest provider)
- Good for teams using multiple LLM providers

## Environment Variables by Provider

### Azure AI Foundry
```env
AZURE_AI_PROJECT_ENDPOINT=https://...
AZURE_OPENAI_RESPONSES_DEPLOYMENT_NAME=gpt-4o
```

### Azure OpenAI
```env
AZURE_OPENAI_ENDPOINT=https://...
AZURE_OPENAI_API_KEY=...          # or use Azure CLI auth
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_API_VERSION=2025-01-01-preview
```

### OpenAI
```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

### Ollama
```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### LiteLLM
```env
LITELLM_API_BASE=http://localhost:4000
LITELLM_API_KEY=sk-litellm
LITELLM_MODEL=gpt-4o
```

## Cost Considerations

| Provider | Pricing Model | Estimated Cost (1M tokens) |
|----------|--------------|---------------------------|
| Azure Foundry | Pay-per-token or provisioned | $2.50-$15 (varies by model) |
| Azure OpenAI | Pay-per-token or provisioned | $2.50-$15 (varies by model) |
| OpenAI | Pay-per-token | $2.50-$15 (varies by model) |
| Ollama | Free (hardware costs) | $0 |
| LiteLLM | Proxy overhead + underlying provider | Varies |

## Local Development Recommendations

1. **Start with Ollama** for tool development and basic testing
2. **Switch to Azure Foundry** for integration testing with production models
3. **Use the config system** to switch providers without code changes:

```python
from taskflow.config import create_client

# Development
client = create_client("ollama")

# Production
client = create_client("azure_foundry")

# Or use default from config file
client = create_client()
```
