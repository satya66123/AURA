
import pytest

from aura.agents.agent import AIAgent, AgentConfig
from aura.mcp.client import MCPClient, MCPClientConfig


@pytest.fixture
def agent():
    return AIAgent(
        AgentConfig(
            name="AURA Assistant",
            description="MCP-enabled AI assistant",
        )
    )


@pytest.fixture
def initialized_client():
    client = MCPClient(MCPClientConfig())
    client.initialize()
    return client


def test_agent_without_mcp_client(agent):
    assert agent.has_mcp_client() is False


def test_agent_connects_initialized_mcp_client(agent, initialized_client):
    result = agent.connect_mcp_client(initialized_client)

    assert result is initialized_client
    assert agent.has_mcp_client() is True


def test_agent_gets_attached_mcp_client(agent, initialized_client):
    agent.connect_mcp_client(initialized_client)

    assert agent.get_mcp_client() is initialized_client


def test_agent_rejects_uninitialized_mcp_client(agent):
    client = MCPClient()

    with pytest.raises(RuntimeError):
        agent.connect_mcp_client(client)


def test_agent_rejects_invalid_client(agent):
    with pytest.raises(TypeError):
        agent.connect_mcp_client("invalid")


def test_agent_get_client_without_attachment(agent):
    with pytest.raises(RuntimeError):
        agent.get_mcp_client()


def test_agent_status_without_mcp(agent):
    status = agent.get_status()

    assert status["mcp_connected"] is False


def test_agent_status_with_mcp(agent, initialized_client):
    agent.connect_mcp_client(initialized_client)

    status = agent.get_status()

    assert status["mcp_connected"] is True
    assert status["name"] == "AURA Assistant"


def test_agent_detects_closed_mcp_client(agent, initialized_client):
    agent.connect_mcp_client(initialized_client)
    initialized_client.close()

    assert agent.has_mcp_client() is False
