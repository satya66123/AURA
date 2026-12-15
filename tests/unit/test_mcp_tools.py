import pytest

from aura.mcp.server import AURAMCPServer
from aura.mcp.tools import register_default_tools


@pytest.fixture
def server():
    return AURAMCPServer()


@pytest.fixture
def registered_tools(server):
    return register_default_tools(server)


def test_register_default_tools(server, registered_tools):
    assert "add_numbers" in registered_tools
    assert "greet_user" in registered_tools


def test_add_numbers(registered_tools):
    assert registered_tools["add_numbers"](10, 20) == 30


def test_add_numbers_with_negative_values(registered_tools):
    assert registered_tools["add_numbers"](-5, 3) == -2


def test_add_numbers_with_decimal_values(registered_tools):
    assert registered_tools["add_numbers"](2.5, 3.5) == 6.0


def test_greet_user(registered_tools):
    result = registered_tools["greet_user"]("Satya")

    assert result == "Hello, Satya! Welcome to AURA."


def test_greet_user_with_different_name(registered_tools):
    result = registered_tools["greet_user"]("AURA")

    assert result == "Hello, AURA! Welcome to AURA."


@pytest.mark.asyncio
async def test_server_lists_registered_tools(server, registered_tools):
    tools = await server.list_tools()

    tool_names = [tool.name for tool in tools]

    assert "add_numbers" in tool_names
    assert "greet_user" in tool_names


@pytest.mark.asyncio
async def test_registered_tool_descriptions(server, registered_tools):
    tools = await server.list_tools()

    descriptions = {
        tool.name: tool.description
        for tool in tools
    }

    assert descriptions["add_numbers"] == (
        "Add two numbers and return their sum."
    )
    assert descriptions["greet_user"] == (
        "Generate a greeting for a user."
    )


def test_register_tool_rejects_empty_name(server):
    with pytest.raises(ValueError):
        server.register_tool("", "Test description")


def test_register_tool_rejects_empty_description(server):
    with pytest.raises(ValueError):
        server.register_tool("test_tool", "")