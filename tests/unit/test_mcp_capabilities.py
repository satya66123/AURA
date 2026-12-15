
import pytest

from aura.mcp.capabilities import (
    MCPTool,
    MCPResource,
    MCPPrompt,
    MCPCapabilityRegistry,
)


def test_create_mcp_tool():
    tool = MCPTool("calculator", "Performs calculations")

    assert tool.name == "calculator"
    assert tool.description == "Performs calculations"


def test_create_mcp_resource():
    resource = MCPResource(
        "aura://config",
        "AURA Configuration",
        "Provides application configuration",
    )

    assert resource.uri == "aura://config"
    assert resource.name == "AURA Configuration"


def test_create_mcp_prompt():
    prompt = MCPPrompt(
        "explain_python",
        "Explains Python concepts",
        "Explain {topic} with an example.",
    )

    assert prompt.name == "explain_python"
    assert "{topic}" in prompt.template


def test_register_and_list_tool():
    registry = MCPCapabilityRegistry()
    tool = MCPTool("calculator", "Performs calculations")

    registry.register_tool(tool)

    assert registry.list_tools() == [tool]


def test_register_and_list_resource():
    registry = MCPCapabilityRegistry()
    resource = MCPResource(
        "aura://config",
        "Configuration",
        "Application configuration",
    )

    registry.register_resource(resource)

    assert registry.list_resources() == [resource]


def test_register_and_list_prompt():
    registry = MCPCapabilityRegistry()
    prompt = MCPPrompt(
        "explain_python",
        "Explains Python",
        "Explain {topic}.",
    )

    registry.register_prompt(prompt)

    assert registry.list_prompts() == [prompt]


def test_duplicate_tool_registration_is_rejected():
    registry = MCPCapabilityRegistry()
    tool = MCPTool("calculator", "Performs calculations")

    registry.register_tool(tool)

    with pytest.raises(ValueError, match="Tool already registered"):
        registry.register_tool(tool)


def test_duplicate_resource_registration_is_rejected():
    registry = MCPCapabilityRegistry()
    resource = MCPResource(
        "aura://config",
        "Configuration",
        "Application configuration",
    )

    registry.register_resource(resource)

    with pytest.raises(ValueError, match="Resource already registered"):
        registry.register_resource(resource)


def test_duplicate_prompt_registration_is_rejected():
    registry = MCPCapabilityRegistry()
    prompt = MCPPrompt(
        "explain_python",
        "Explains Python",
        "Explain {topic}.",
    )

    registry.register_prompt(prompt)

    with pytest.raises(ValueError, match="Prompt already registered"):
        registry.register_prompt(prompt)


def test_empty_tool_name_is_rejected():
    with pytest.raises(ValueError, match="Tool name cannot be empty"):
        MCPTool(" ", "Performs calculations")


def test_empty_resource_uri_is_rejected():
    with pytest.raises(ValueError, match="Resource URI cannot be empty"):
        MCPResource(" ", "Configuration", "Application configuration")


def test_empty_prompt_template_is_rejected():
    with pytest.raises(ValueError, match="Prompt template cannot be empty"):
        MCPPrompt("explain", "Explains Python", " ")


def test_empty_registry_summary():
    registry = MCPCapabilityRegistry()

    assert registry.get_summary() == {
        "tools": [],
        "resources": [],
        "prompts": [],
    }
