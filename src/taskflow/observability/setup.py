"""Observability setup — configure OpenTelemetry for agent tracing.

Integrates OpenTelemetry with the Agent Framework's built-in tracing
to provide distributed tracing, metrics, and log correlation.

Usage:
    from taskflow.observability.setup import setup_observability

    setup_observability(service_name="taskflow")
"""

from __future__ import annotations

from typing import Any


def setup_observability(
    service_name: str = "taskflow",
    *,
    endpoint: str | None = None,
    console_export: bool = False,
    log_level: str = "INFO",
) -> dict[str, Any]:
    """Configure OpenTelemetry for agent tracing and observability.

    Sets up:
    - Trace provider with OTLP exporter
    - Span processor for batch export
    - Service resource attributes
    - Console exporter (optional, for debugging)

    Args:
        service_name: Name of the service for trace attribution.
        endpoint: OTLP collector endpoint. Defaults to http://localhost:4317.
        console_export: If True, also export traces to console.
        log_level: Log level for the tracing logger.

    Returns:
        Dict with references to the configured providers.
    """
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import (
            BatchSpanProcessor,
            ConsoleSpanExporter,
        )
    except ImportError:
        print(
            "OpenTelemetry packages not installed. "
            "Install with: uv pip install 'agent-framework-getting-started[observability]'"
        )
        return {"status": "not_configured", "reason": "missing_dependencies"}

    # Create resource with service name
    resource = Resource.create(
        {
            "service.name": service_name,
            "service.version": "0.1.0",
        }
    )

    # Create tracer provider
    provider = TracerProvider(resource=resource)

    # Add OTLP exporter
    otlp_endpoint = endpoint or "http://localhost:4317"
    otlp_exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))

    # Optionally add console exporter for debugging
    if console_export:
        console_exporter = ConsoleSpanExporter()
        provider.add_span_processor(BatchSpanProcessor(console_exporter))

    # Set as global tracer provider
    trace.set_tracer_provider(provider)

    result: dict[str, Any] = {
        "status": "configured",
        "service_name": service_name,
        "endpoint": otlp_endpoint,
        "console_export": console_export,
        "provider": provider,
    }

    print(f"Observability configured for '{service_name}'")
    print(f"  OTLP endpoint: {otlp_endpoint}")
    if console_export:
        print("  Console export: enabled")

    return result


def get_tracer(name: str = "taskflow") -> Any:
    """Get a tracer instance for creating spans.

    Args:
        name: Tracer name, typically the module name.

    Returns:
        An OpenTelemetry Tracer instance, or a no-op tracer if not configured.
    """
    try:
        from opentelemetry import trace

        return trace.get_tracer(name)
    except ImportError:
        return None


def create_span(tracer: Any, name: str, attributes: dict[str, Any] | None = None) -> Any:
    """Create a tracing span.

    Args:
        tracer: The tracer instance from get_tracer().
        name: Span name.
        attributes: Optional span attributes.

    Returns:
        A context manager for the span, or None if tracing is not available.
    """
    if tracer is None:
        return None
    return tracer.start_as_current_span(name, attributes=attributes or {})
