# Appendix: Azure AI Foundry Provisioning

Step-by-step guide to provisioning Azure resources for the Agent Framework.

## Prerequisites

- An Azure subscription
- Azure CLI installed (`az --version`)

## Step 1: Create a Resource Group

```bash
az group create \
  --name rg-agent-framework \
  --location eastus2
```

## Step 2: Create an Azure AI Hub

```bash
az ml workspace create \
  --kind hub \
  --name hub-agent-framework \
  --resource-group rg-agent-framework \
  --location eastus2
```

## Step 3: Create an Azure AI Project

```bash
az ml workspace create \
  --kind project \
  --name project-agent-framework \
  --resource-group rg-agent-framework \
  --hub-id /subscriptions/<sub-id>/resourceGroups/rg-agent-framework/providers/Microsoft.MachineLearningServices/workspaces/hub-agent-framework
```

## Step 4: Deploy a Model

Deploy GPT-4o (or another model) to your project:

```bash
az cognitiveservices account deployment create \
  --name <cognitive-services-account> \
  --resource-group rg-agent-framework \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version "2024-11-20" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name Standard
```

## Step 5: Get Your Endpoint

Find the project endpoint in the Azure portal:

1. Navigate to your Azure AI project
2. Go to **Overview**
3. Copy the **Project endpoint** URL

Or via CLI:

```bash
az ml workspace show \
  --name project-agent-framework \
  --resource-group rg-agent-framework \
  --query "discovery_url" -o tsv
```

## Step 6: Configure Environment Variables

Create a `.env` file in your project root:

```env
AZURE_AI_PROJECT_ENDPOINT=https://your-project.services.ai.azure.com/api/projects/your-project-id
AZURE_AI_API_KEY=your-api-key-here
AZURE_OPENAI_RESPONSES_DEPLOYMENT_NAME=gpt-4o
```

## Step 7: Get Your API Key

1. Navigate to your Azure AI project in the portal
2. Go to **Overview** → **Keys and Endpoint**
3. Copy **Key 1** or **Key 2**
4. Set it as `AZURE_AI_API_KEY` in your `.env` file

For production, you can alternatively use managed identity or `AzureCliCredential` (remove the API key
and the config factory will fall back to `az login` credentials).

## Step 8: Verify

Run the hello agent example:

```bash
uv run python examples/01_hello_agent/hello_azure_foundry.py
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `AZURE_AI_PROJECT_ENDPOINT not set` | Check your `.env` file |
| `AuthenticationError` | Check `AZURE_AI_API_KEY` in `.env`, or run `az login` if using CLI auth |
| `DeploymentNotFound` | Verify the deployment name matches |
| `RateLimitExceeded` | Increase SKU capacity or add retry logic |
| `InvalidRequest` | Check model version compatibility |

## Cost Management

- Use the **Free tier** for development (limited requests)
- Set up **budgets and alerts** in Azure Cost Management
- Use **Ollama** for local development to minimize cloud costs
- Consider **provisioned throughput** for production workloads
