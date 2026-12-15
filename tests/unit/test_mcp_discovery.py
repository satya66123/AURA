from types import SimpleNamespace

import pytest


from aura.mcp.discovery import (
    DiscoveredMCPTool,
    MCPToolDiscovery,
)


def test_discovered_tool_creation():
    tool = DiscoveredMCPTool(
        name="add_numbers",
        description="Add two numbers.",
    )

    assert tool.name == "add_numbers"
    assert tool.description == "Add two numbers."


def test_discovery_initialization():
    discovery = MCPToolDiscovery(
        SimpleNamespace(command="python")
    )

    assert discovery.server_parameters.command == "python"


def test_empty_discovered_tools():
    response = SimpleNamespace(tools=[])

    tools = [
        DiscoveredMCPTool(
            name=tool.name,
            description=tool.description or "",
        )
        for tool in response.tools
    ]

    assert tools == []


def test_convert_discovered_tools():
    response = SimpleNamespace(
        tools=[
            SimpleNamespace(
                name="add_numbers",
                description="Add two numbers.",
            ),
            SimpleNamespace(
                name="greet_user",
                description="Greet a user.",
            ),
        ]
    )

    tools = [
        DiscoveredMCPTool(
            name=tool.name,
            description=tool.description or "",
        )
        for tool in response.tools
    ]

    assert len(tools) == 2
    assert tools[0].name == "add_numbers"
    assert tools[1].name == "greet_user"


def test_missing_tool_description():
    response = SimpleNamespace(
        tools=[
            SimpleNamespace(
                name="example_tool",
                description=None,
            )
        ]
    )

    tools = [
        DiscoveredMCPTool(
            name=tool.name,
            description=tool.description or "",
        )
        for tool in response.tools
    ]

    assert tools[0].description == ""


def test_discovered_tool_is_immutable():
    tool = DiscoveredMCPTool("test", "Description")

    with pytest.raises(AttributeError):
        tool.name = "changed"


def test_convert_tool_extracts_description_and_schema():
    tool = SimpleNamespace(
        name="add_numbers",
        description="Add two numbers and return their sum.",
        inputSchema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["a", "b"],
        },
    )

    result = MCPToolDiscovery._convert_tool(tool)

    assert result.name == "add_numbers"
    assert result.description == "Add two numbers and return their sum."
    assert result.input_schema == tool.inputSchema


def test_convert_tool_extracts_required_parameters():
    tool = SimpleNamespace(
        name="greet_user",
        description="Generate a greeting.",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string"},
            },
            "required": ["name"],
        },
    )

    result = MCPToolDiscovery._convert_tool(tool)

    assert result.required_parameters == ("name",)


def test_convert_tool_extracts_parameter_types():
    tool = SimpleNamespace(
        name="add_numbers",
        description="Add two numbers.",
        inputSchema={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["a", "b"],
        },
    )

    result = MCPToolDiscovery._convert_tool(tool)

    assert result.parameter_types == {
        "a": "number",
        "b": "number",
    }


def test_convert_tool_handles_optional_parameters():
    tool = SimpleNamespace(
        name="greet_user",
        description="Generate a greeting.",
        inputSchema={
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "language": {"type": "string"},
            },
            "required": ["name"],
        },
    )

    result = MCPToolDiscovery._convert_tool(tool)

    assert result.required_parameters == ("name",)
    assert "language" in result.parameter_types
