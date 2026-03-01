# Phase 10: Production

This phase covers production concerns: observability, testing tools, deployment, and operational best practices.

## OpenTelemetry Integration

Set up distributed tracing for your agents:

```python
from taskflow.observability.setup import setup_observability, get_tracer

# Configure at application startup
setup_observability(
    service_name="my-agent-service",
    endpoint="http://otel-collector:4317",
)

# Create spans for custom operations
tracer = get_tracer("my-module")
with tracer.start_as_current_span("process-task") as span:
    span.set_attribute("task.id", task_id)
    result = await agent.run(message)
```

The Agent Framework auto-instruments:
- `agent.run()` calls
- Tool invocations
- MCP server communications
- Workflow executor steps

## DevUI for Testing

Launch an interactive web interface during development:

```python
from taskflow.hosting.devui_server import launch_devui

launch_devui(agent, port=5001)
```

DevUI provides:
- Interactive chat with the agent
- Tool call inspection and debugging
- Conversation history viewer
- Response format testing

## Azure Functions Deployment

Deploy agents as serverless functions:

```python
from taskflow.hosting.azure_functions import create_function_handler

handler = create_function_handler(agent)

@app.route(route="agent", methods=["POST"])
async def agent_endpoint(req):
    return await handler(req)
```

### Deployment Steps

1. Create an Azure Functions app (Python 3.12+)
2. Add agent-framework dependencies to requirements.txt
3. Configure environment variables for your provider
4. Deploy with `func azure functionapp publish`

## Production Checklist

### Security
- [ ] Environment variables for all secrets (no hardcoded credentials)
- [ ] API keys or managed identity for Azure services (never commit keys to git)
- [ ] Input validation on all user-facing endpoints
- [ ] Rate limiting on API endpoints

### Observability
- [ ] OpenTelemetry configured with production OTLP endpoint
- [ ] Structured logging with correlation IDs
- [ ] Health check endpoints
- [ ] Error alerting configured

### Performance
- [ ] Agent client instances are reused (not created per-request)
- [ ] MCP connections are pooled where possible
- [ ] Workflow checkpointing enabled for long-running workflows
- [ ] Timeouts configured for all external calls

### Reliability
- [ ] Graceful shutdown handling
- [ ] Circuit breakers for external dependencies
- [ ] Retry logic with exponential backoff
- [ ] Dead letter queues for failed tasks

### Testing
- [ ] Unit tests for all tools and executors
- [ ] Integration tests with mock LLM responses
- [ ] DevUI testing for interactive scenarios
- [ ] Load testing for production traffic estimates

## Examples

| Example | Purpose | File |
|---------|---------|------|
| Observability | OpenTelemetry setup | `examples/10_production/observability.py` |
| DevUI | Interactive testing | `examples/10_production/devui_testing.py` |
