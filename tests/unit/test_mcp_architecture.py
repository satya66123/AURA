
from aura.mcp.architecture import MCPArchitecture


def test_mcp_protocol_name():
    architecture = MCPArchitecture()

    assert architecture.protocol_name == "Model Context Protocol"


def test_mcp_roles():
    architecture = MCPArchitecture()

    assert architecture.get_roles() == (
        "host",
        "client",
        "server",
    )


def test_mcp_capabilities():
    architecture = MCPArchitecture()

    assert architecture.get_capabilities() == (
        "tools",
        "resources",
        "prompts",
    )


def test_mcp_transports():
    architecture = MCPArchitecture()

    assert architecture.get_transports() == (
        "stdio",
        "streamable_http",
    )


def test_mcp_architecture_details():
    architecture = MCPArchitecture()

    result = architecture.get_architecture()

    assert result["host"] == "AURA Application"
    assert result["client"] == "AURA MCP Client"
    assert result["server"] == "External MCP Server"
