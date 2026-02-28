"""Azure Functions hosting — deploy agents as serverless functions.

Provides utilities for hosting Agent Framework agents on Azure Functions,
enabling serverless deployment with HTTP triggers.

Usage:
    from taskflow.hosting.azure_functions import create_function_handler

    # In your Azure Functions app:
    handler = create_function_handler(agent)
"""

from __future__ import annotations

from typing import Any

from agent_framework import Agent


def create_function_handler(
    agent: Agent,
    *,
    max_turns: int = 10,
) -> Any:
    """Create an Azure Functions HTTP trigger handler for an agent.

    Wraps an agent in a handler compatible with Azure Functions,
    processing incoming HTTP requests as agent messages and returning
    the agent's response.

    Args:
        agent: The Agent to host.
        max_turns: Maximum number of turns per request.

    Returns:
        An async function suitable for use as an Azure Functions handler.

    Example Azure Functions setup::

        import azure.functions as func
        from taskflow.hosting.azure_functions import create_function_handler

        app = func.FunctionApp()
        agent = create_my_agent()
        handler = create_function_handler(agent)

        @app.function_name("agent")
        @app.route(route="agent", methods=["POST"])
        async def agent_endpoint(req: func.HttpRequest) -> func.HttpResponse:
            return await handler(req)
    """

    async def handler(req: Any) -> Any:
        """Process an HTTP request through the agent.

        Expects a JSON body with a 'message' field.
        Returns the agent's response as JSON.
        """
        try:
            import azure.functions as func
        except ImportError:
            raise ImportError(
                "azure-functions package is required for Azure Functions hosting. "
                "Install with: pip install azure-functions"
            )

        try:
            body = req.get_json()
            message = body.get("message", "")

            if not message:
                return func.HttpResponse(
                    '{"error": "Missing message field"}',
                    status_code=400,
                    mimetype="application/json",
                )

            response = await agent.run(message)

            import json

            return func.HttpResponse(
                json.dumps({"response": response.text}),
                status_code=200,
                mimetype="application/json",
            )

        except Exception as e:
            import json

            return func.HttpResponse(
                json.dumps({"error": str(e)}),
                status_code=500,
                mimetype="application/json",
            )

    return handler


def get_function_app_config() -> dict[str, Any]:
    """Get recommended Azure Functions configuration for agent hosting.

    Returns:
        Dict with recommended Azure Functions settings.
    """
    return {
        "runtime": "python",
        "runtime_version": "3.12",
        "function_app_settings": {
            "FUNCTIONS_WORKER_RUNTIME": "python",
            "AzureWebJobsFeatureFlags": "EnableWorkerIndexing",
        },
        "host_json": {
            "version": "2.0",
            "extensions": {
                "http": {
                    "routePrefix": "api",
                    "maxConcurrentRequests": 100,
                    "requestTimeout": "00:05:00",
                }
            },
        },
        "requirements": [
            "azure-functions",
            "agent-framework-core",
            "agent-framework-azure-ai",
        ],
    }
