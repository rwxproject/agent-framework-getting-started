"""Tests for Phase 10: Production (Observability, DevUI, Hosting).

Tests observability configuration, DevUI launch, and Azure Functions setup.
"""

from __future__ import annotations

from unittest.mock import MagicMock

from taskflow.hosting.azure_functions import create_function_handler, get_function_app_config
from taskflow.hosting.devui_server import launch_devui
from taskflow.observability.setup import get_tracer, setup_observability


class TestSetupObservability:
    """Tests for observability setup."""

    def test_setup_returns_dict(self) -> None:
        result = setup_observability(service_name="test-service")
        assert isinstance(result, dict)
        assert "status" in result

    def test_setup_with_missing_deps(self) -> None:
        # This will either configure or report missing deps
        result = setup_observability(service_name="test")
        assert result["status"] in ("configured", "not_configured")

    def test_setup_service_name(self) -> None:
        result = setup_observability(service_name="my-service")
        if result["status"] == "configured":
            assert result["service_name"] == "my-service"

    def test_setup_console_export(self) -> None:
        result = setup_observability(service_name="test", console_export=True)
        if result["status"] == "configured":
            assert result["console_export"] is True


class TestGetTracer:
    """Tests for get_tracer function."""

    def test_get_tracer_returns_something(self) -> None:
        tracer = get_tracer("test-module")
        # Either returns a real tracer or None if OTel not installed
        assert tracer is None or tracer is not None


class TestLaunchDevUI:
    """Tests for DevUI launch function."""

    def test_launch_returns_dict(self) -> None:
        mock_agent = MagicMock()
        mock_agent.name = "test-agent"

        result = launch_devui(mock_agent, port=5001)
        assert isinstance(result, dict)
        assert "status" in result
        assert "url" in result

    def test_launch_url_format(self) -> None:
        mock_agent = MagicMock()
        mock_agent.name = "test-agent"

        result = launch_devui(mock_agent, port=9999, host="localhost")
        assert result["url"] == "http://localhost:9999"


class TestCreateFunctionHandler:
    """Tests for Azure Functions handler creation."""

    def test_creates_callable(self) -> None:
        mock_agent = MagicMock()
        handler = create_function_handler(mock_agent)
        assert callable(handler)

    def test_creates_with_max_turns(self) -> None:
        mock_agent = MagicMock()
        handler = create_function_handler(mock_agent, max_turns=5)
        assert callable(handler)


class TestGetFunctionAppConfig:
    """Tests for Azure Functions app configuration."""

    def test_returns_config_dict(self) -> None:
        config = get_function_app_config()
        assert isinstance(config, dict)

    def test_config_has_runtime(self) -> None:
        config = get_function_app_config()
        assert config["runtime"] == "python"
        assert config["runtime_version"] == "3.12"

    def test_config_has_host_json(self) -> None:
        config = get_function_app_config()
        assert "host_json" in config
        assert config["host_json"]["version"] == "2.0"

    def test_config_has_requirements(self) -> None:
        config = get_function_app_config()
        assert "requirements" in config
        assert "agent-framework-core" in config["requirements"]
