import pytest

from aura.mcp.prompts import (
    MCPPromptConfig,
    MCPPromptRegistry,
)


@pytest.fixture
def registry():
    return MCPPromptRegistry()


@pytest.fixture
def prompt_config():
    return MCPPromptConfig(
        name="summarize_text",
        description="Summarize the supplied text.",
        template="Summarize the following text: {text}",
    )


def test_create_prompt_config(prompt_config):
    assert prompt_config.name == "summarize_text"
    assert prompt_config.description == "Summarize the supplied text."


def test_empty_prompt_name():
    with pytest.raises(ValueError):
        MCPPromptConfig("", "Description", "Template")


def test_empty_prompt_description():
    with pytest.raises(ValueError):
        MCPPromptConfig("test", "", "Template")


def test_empty_prompt_template():
    with pytest.raises(ValueError):
        MCPPromptConfig("test", "Description", "")


def test_get_required_arguments(prompt_config):
    assert prompt_config.get_required_arguments() == {"text"}


def test_register_prompt(registry, prompt_config):
    result = registry.register_prompt(prompt_config)

    assert result == prompt_config


def test_reject_invalid_prompt_config(registry):
    with pytest.raises(TypeError):
        registry.register_prompt("invalid")


def test_duplicate_prompt_registration(registry, prompt_config):
    registry.register_prompt(prompt_config)

    with pytest.raises(ValueError):
        registry.register_prompt(prompt_config)


def test_get_prompt(registry, prompt_config):
    registry.register_prompt(prompt_config)

    result = registry.get_prompt(
        "summarize_text",
        {"text": "MCP is a communication protocol."},
    )

    assert result == (
        "Summarize the following text: MCP is a communication protocol."
    )


def test_get_prompt_with_multiple_arguments(registry):
    config = MCPPromptConfig(
        name="explain_topic",
        description="Explain a topic at a selected level.",
        template="Explain {topic} for a {level} audience.",
    )

    registry.register_prompt(config)

    result = registry.get_prompt(
        "explain_topic",
        {"topic": "MCP", "level": "beginner"},
    )

    assert result == "Explain MCP for a beginner audience."


def test_missing_prompt_argument(registry, prompt_config):
    registry.register_prompt(prompt_config)

    with pytest.raises(ValueError, match="Missing prompt arguments"):
        registry.get_prompt("summarize_text", {})


def test_unexpected_prompt_argument(registry, prompt_config):
    registry.register_prompt(prompt_config)

    with pytest.raises(ValueError, match="Unexpected prompt arguments"):
        registry.get_prompt(
            "summarize_text",
            {"text": "Example", "extra": "value"},
        )


def test_get_unknown_prompt(registry):
    with pytest.raises(KeyError):
        registry.get_prompt("unknown_prompt")


def test_list_prompts(registry, prompt_config):
    registry.register_prompt(prompt_config)

    prompts = registry.list_prompts()

    assert len(prompts) == 1
    assert prompts[0].name == "summarize_text"


def test_empty_registry_summary(registry):
    summary = registry.get_summary()

    assert summary["prompt_count"] == 0
    assert summary["prompts"] == []


def test_prompt_summary(registry, prompt_config):
    registry.register_prompt(prompt_config)

    summary = registry.get_summary()

    assert summary["prompt_count"] == 1
    assert summary["prompts"][0]["name"] == "summarize_text"
    assert summary["prompts"][0]["required_arguments"] == ["text"]

from aura.mcp.server import AURAMCPServer


@pytest.mark.asyncio
async def test_fastmcp_prompt_registration():
    server = AURAMCPServer()

    config = MCPPromptConfig(
        name="summarize_text",
        description="Summarize supplied text.",
        template="Summarize this text: {text}",
    )

    server.register_prompt(config)

    prompts = await server.list_prompts()

    prompt_names = [prompt.name for prompt in prompts]

    assert "summarize_text" in prompt_names