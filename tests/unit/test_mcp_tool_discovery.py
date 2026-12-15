
import pytest

from aura.mcp.client import MCPClient
from aura.agents.mcp_tool_discovery import (
    DiscoveredMCPTool,
    MCPToolDiscovery,
)


@pytest.fixture
def client():
    mcp_client = MCPClient()
    mcp_client.initialize()
    return mcp_client


@pytest.fixture
def discovery(client):
    return MCPToolDiscovery(client)


def test_discover_single_tool(discovery):
    tools = [
        {
            "name": "add_numbers",
            "description": "Add two numbers",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
            },
        }
    ]

    result = discovery.discover(tools)

    assert len(result) == 1
    assert result[0].name == "add_numbers"


def test_discover_multiple_tools(discovery):
    tools = [
        {"name": "add_numbers", "description": "Add numbers", "inputSchema": {}},
        {"name": "greet_user", "description": "Greet user", "inputSchema": {}},
    ]

    result = discovery.discover(tools)

    assert len(result) == 2


def test_discover_empty_list(discovery):
    assert discovery.discover([]) == ()


def test_reject_uninitialized_client():
    with pytest.raises(RuntimeError):
        MCPToolDiscovery(MCPClient())


def test_reject_invalid_client():
    with pytest.raises(TypeError):
        MCPToolDiscovery("invalid")


def test_reject_non_list_tools(discovery):
    with pytest.raises(TypeError):
        discovery.discover("invalid")


def test_reject_invalid_tool_entry(discovery):
    with pytest.raises(TypeError):
        discovery.discover(["invalid"])


def test_discovered_tool_rejects_empty_name():
    with pytest.raises(ValueError):
        DiscoveredMCPTool("", "Description", {})


def test_discovered_tool_rejects_invalid_description():
    with pytest.raises(TypeError):
        DiscoveredMCPTool("test_tool", None, {})


def test_discovered_tool_rejects_invalid_schema():
    with pytest.raises(TypeError):
        DiscoveredMCPTool("test_tool", "Description", [])
