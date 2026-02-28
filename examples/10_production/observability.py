"""Observability — set up OpenTelemetry tracing for agents.

Demonstrates configuring OpenTelemetry for distributed tracing
of agent operations, enabling production monitoring and debugging.

Usage:
    uv run python examples/10_production/observability.py
"""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

load_dotenv()

from taskflow.observability.setup import get_tracer, setup_observability


async def main() -> None:
    print("=== Observability Setup ===\n")

    # Set up observability with console export for demonstration
    result = setup_observability(
        service_name="taskflow-demo",
        console_export=True,
    )

    print(f"\nSetup result: {result['status']}")

    if result["status"] == "configured":
        # Get a tracer and create sample spans
        tracer = get_tracer("taskflow.examples")
        if tracer:
            with tracer.start_as_current_span("example-operation") as span:
                span.set_attribute("operation.type", "demo")
                span.set_attribute("agent.name", "taskflow-demo")

                with tracer.start_as_current_span("sub-operation") as child_span:
                    child_span.set_attribute("step", "processing")
                    await asyncio.sleep(0.1)  # Simulate work

            print("\nSample spans created and exported.")
    else:
        print(f"\nNote: {result.get('reason', 'unknown')}")
        print("Install observability dependencies:")
        print("  uv pip install 'agent-framework-getting-started[observability]'")

    print("\n--- Observability in Production ---")
    print("  1. Deploy an OTLP collector (Jaeger, Zipkin, Azure Monitor)")
    print("  2. Set the OTLP endpoint in setup_observability()")
    print("  3. Agent Framework auto-instruments agent.run() calls")
    print("  4. View traces in your observability platform")
    print("  5. Correlate agent operations with downstream services")


if __name__ == "__main__":
    asyncio.run(main())
