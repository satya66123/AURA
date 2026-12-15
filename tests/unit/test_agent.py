
import pytest

from aura.agents.agent import AgentConfig, AIAgent

def test_create_agent_config():
    config = AgentConfig(
        name="AURA Assistant",
        description="A basic AI agent",
    )

    assert config.name == "AURA Assistant"
    assert config.description == "A basic AI agent"

def test_agent_initialization():
    config = AgentConfig(
        name="AURA Assistant",
        description="A basic AI agent",
    )

    agent = AIAgent(config)

    assert agent.name == "AURA Assistant"
    assert agent.description == "A basic AI agent"

def test_agent_status():
    config = AgentConfig(
        name="AURA Assistant",
        description="A basic AI agent",
    )

    agent = AIAgent(config)
    status = agent.get_status()

    assert status["name"] == "AURA Assistant"
    assert status["description"] == "A basic AI agent"
    assert status["status"] == "initialized"

def test_empty_agent_name_is_rejected():
    with pytest.raises(ValueError, match="Agent name cannot be empty"):
        AgentConfig(name="", description="Test agent")

def test_empty_agent_description_is_rejected():
    with pytest.raises(ValueError, match="Agent description cannot be empty"):
        AgentConfig(name="AURA", description="")

def test_agent_config_is_immutable():
    config = AgentConfig(
        name="AURA",
        description="Test agent",
    )

    with pytest.raises(AttributeError):
        config.name = "Changed"