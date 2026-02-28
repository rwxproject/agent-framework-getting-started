---
name: add-observability
description: Add OpenTelemetry instrumentation for tracing agent runs
---

# /add-observability

Add OpenTelemetry observability to the project for tracing agent runs, tool calls, and LLM interactions.

## Steps

1. Install observability dependencies:
   ```
   uv sync --extra observability
   ```

2. Generate the instrumentation module in `src/taskflow/observability/`:

```python
from __future__ import annotations

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def setup_tracing(service_name: str = "taskflow") -> None:
    """Initialize OpenTelemetry tracing.

    Exports spans to the OTLP endpoint configured via OTEL_EXPORTER_OTLP_ENDPOINT
    environment variable (defaults to http://localhost:4317).
    """
    resource = Resource.create({"service.name": service_name})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter()
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
```

3. Generate tracing middleware in `src/taskflow/middleware/`:

```python
from __future__ import annotations

from opentelemetry import trace

from agent_framework import AgentMiddleware, ChatMiddleware, FunctionMiddleware

tracer = trace.get_tracer("taskflow")


class TracingAgentMiddleware(AgentMiddleware):
    """Traces agent runs with OpenTelemetry spans."""

    async def on_agent_start(self, context):
        span = tracer.start_span(f"agent.{context.agent.name}")
        context.metadata["_trace_span"] = span

    async def on_agent_end(self, context, result):
        span = context.metadata.get("_trace_span")
        if span:
            span.set_attribute("agent.output_length", len(str(result.final_output)))
            span.end()


class TracingFunctionMiddleware(FunctionMiddleware):
    """Traces tool executions with OpenTelemetry spans."""

    async def on_function_start(self, context, function_call):
        span = tracer.start_span(f"tool.{function_call.name}")
        context.metadata[f"_tool_span_{function_call.name}"] = span

    async def on_function_end(self, context, function_call, result):
        span = context.metadata.get(f"_tool_span_{function_call.name}")
        if span:
            span.set_attribute("tool.result_length", len(str(result)))
            span.end()
```

4. Show the user how to wire it up:

```python
from taskflow.observability import setup_tracing
from taskflow.middleware.tracing import TracingAgentMiddleware, TracingFunctionMiddleware

setup_tracing()

agent = Agent(
    name="my-agent",
    instructions="...",
    chat_client=client,
    middleware=[TracingAgentMiddleware(), TracingFunctionMiddleware()],
)
```

5. Add `.env` variables:
   ```
   OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
   OTEL_SERVICE_NAME=taskflow
   ```

6. Suggest running a local collector for development:
   ```
   # Using Jaeger all-in-one:
   docker run -d --name jaeger -p 16686:16686 -p 4317:4317 jaegertracing/all-in-one
   # View traces at http://localhost:16686
   ```
