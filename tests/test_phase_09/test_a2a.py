"""Tests for Phase 9: A2A Protocol and Declarative Agents.

Tests A2A client/server setup and YAML loading for declarative definitions.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from taskflow.a2a.client import A2AClient, A2AAgentCard, A2AResponse
from taskflow.a2a.server import A2AServer, A2AServerConfig, AgentCard, create_a2a_server


# --- Agent Card Tests ---

class TestAgentCard:
    """Tests for the AgentCard data class."""

    def test_default_values(self) -> None:
        card = AgentCard(name="test", description="A test agent")
        assert card.name == "test"
        assert card.skills == []
        assert card.version == "1.0.0"

    def test_with_skills(self) -> None:
        card = AgentCard(
            name="task-agent",
            description="Manages tasks",
            skills=["create", "list", "update"],
        )
        assert len(card.skills) == 3
        assert "create" in card.skills

    def test_to_dict(self) -> None:
        card = AgentCard(
            name="test",
            description="Test agent",
            skills=["skill1"],
            endpoint="http://localhost:5000",
        )
        d = card.to_dict()
        assert d["name"] == "test"
        assert d["skills"] == ["skill1"]
        assert d["endpoint"] == "http://localhost:5000"


# --- A2A Server Tests ---

class TestA2AServerConfig:
    """Tests for A2AServerConfig."""

    def test_default_values(self) -> None:
        config = A2AServerConfig()
        assert config.host == "0.0.0.0"
        assert config.port == 5000
        assert config.agent_card is None


class TestCreateA2AServer:
    """Tests for the create_a2a_server factory function."""

    def test_creates_server_with_defaults(self) -> None:
        # We need a mock agent since we can't easily create a real one without a client
        from unittest.mock import MagicMock

        mock_agent = MagicMock()
        mock_agent.name = "test-agent"

        server = create_a2a_server(agent=mock_agent)
        assert isinstance(server, A2AServer)
        assert server.agent_card.name == "test-agent"

    def test_creates_server_with_custom_config(self) -> None:
        from unittest.mock import MagicMock

        mock_agent = MagicMock()
        mock_agent.name = "test-agent"

        server = create_a2a_server(
            agent=mock_agent,
            host="127.0.0.1",
            port=8080,
            name="Custom Agent",
            description="A custom agent",
            skills=["skill-a", "skill-b"],
        )
        assert server.agent_card.name == "Custom Agent"
        assert server.agent_card.description == "A custom agent"
        assert len(server.agent_card.skills) == 2
        assert server.endpoint == "http://127.0.0.1:8080"


# --- A2A Client Tests ---

class TestA2AClient:
    """Tests for the A2AClient."""

    def test_initial_state(self) -> None:
        client = A2AClient()
        assert not client.is_connected
        assert client.endpoint is None

    @pytest.mark.asyncio
    async def test_connect(self) -> None:
        client = A2AClient()
        await client.connect("http://localhost:5000")
        assert client.is_connected
        assert client.endpoint == "http://localhost:5000"

    @pytest.mark.asyncio
    async def test_disconnect(self) -> None:
        client = A2AClient()
        await client.connect("http://localhost:5000")
        await client.disconnect()
        assert not client.is_connected

    @pytest.mark.asyncio
    async def test_get_agent_card_when_connected(self) -> None:
        client = A2AClient()
        await client.connect("http://localhost:5000")
        card = await client.get_agent_card()
        assert isinstance(card, A2AAgentCard)
        assert card.endpoint == "http://localhost:5000"

    @pytest.mark.asyncio
    async def test_get_agent_card_when_disconnected(self) -> None:
        client = A2AClient()
        with pytest.raises(RuntimeError, match="Not connected"):
            await client.get_agent_card()

    @pytest.mark.asyncio
    async def test_send_task(self) -> None:
        client = A2AClient()
        await client.connect("http://localhost:5000")
        response = await client.send_task("Create a task")
        assert isinstance(response, A2AResponse)
        assert response.status == "completed"
        assert "Create a task" in response.result

    @pytest.mark.asyncio
    async def test_send_task_when_disconnected(self) -> None:
        client = A2AClient()
        with pytest.raises(RuntimeError, match="Not connected"):
            await client.send_task("test")


# --- Declarative YAML Tests ---

class TestDeclarativeYAML:
    """Tests for declarative YAML loading."""

    @pytest.fixture
    def agent_yaml_path(self) -> Path:
        return (
            Path(__file__).resolve().parent.parent.parent
            / "src"
            / "taskflow"
            / "declarative"
            / "agents"
            / "task_agent.yaml"
        )

    @pytest.fixture
    def workflow_yaml_path(self) -> Path:
        return (
            Path(__file__).resolve().parent.parent.parent
            / "src"
            / "taskflow"
            / "declarative"
            / "workflows"
            / "task_pipeline.yaml"
        )

    def test_load_agent_yaml(self, agent_yaml_path: Path) -> None:
        with open(agent_yaml_path) as f:
            config = yaml.safe_load(f)
        assert config["name"] == "task-agent"
        assert config["type"] == "agent"
        assert "instructions" in config
        assert "tools" in config
        assert len(config["tools"]) > 0

    def test_agent_yaml_has_client_config(self, agent_yaml_path: Path) -> None:
        with open(agent_yaml_path) as f:
            config = yaml.safe_load(f)
        assert "client" in config
        assert "provider" in config["client"]

    def test_load_workflow_yaml(self, workflow_yaml_path: Path) -> None:
        with open(workflow_yaml_path) as f:
            config = yaml.safe_load(f)
        assert config["name"] == "task-pipeline"
        assert config["type"] == "workflow"
        assert "executors" in config
        assert "edges" in config
        assert config["start"] == "classifier"

    def test_workflow_yaml_has_executors(self, workflow_yaml_path: Path) -> None:
        with open(workflow_yaml_path) as f:
            config = yaml.safe_load(f)
        executors = config["executors"]
        assert "classifier" in executors
        assert "router" in executors
        assert "notifier" in executors

    def test_workflow_yaml_has_edges(self, workflow_yaml_path: Path) -> None:
        with open(workflow_yaml_path) as f:
            config = yaml.safe_load(f)
        edges = config["edges"]
        assert len(edges) >= 2
        # First edge should be classifier -> router
        assert edges[0]["from"] == "classifier"
        assert edges[0]["to"] == "router"
