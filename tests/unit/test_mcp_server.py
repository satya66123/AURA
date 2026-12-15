import pytest

from mcp.server.fastmcp import FastMCP

from aura.mcp.server import (
    AURAMCPServer,
    MCPServerConfig,
    create_server,
)


def test_default_server_configuration():
    server = AURAMCPServer()

    assert server.config.name == "AURA MCP Server"
    assert server.config.version == "1.0.0"


def test_custom_server_configuration():
    config = MCPServerConfig(
        name="Test MCP Server",
        version="2.0.0",
    )

    server = AURAMCPServer(config)

    assert server.config == config


def test_empty_server_name():
    with pytest.raises(ValueError):
        MCPServerConfig(name="")


def test_empty_server_version():
    with pytest.raises(ValueError):
        MCPServerConfig(version="")


def test_server_initialization():
    server = AURAMCPServer()

    assert server.server is not None


def test_server_uses_fastmcp():
    server = AURAMCPServer()

    assert isinstance(server.get_server(), FastMCP)


def test_get_server_returns_same_instance():
    server = AURAMCPServer()

    assert server.get_server() is server.get_server()


def test_create_server():
    server = create_server()

    assert isinstance(server, AURAMCPServer)


def test_create_server_with_custom_config():
    config = MCPServerConfig(name="Custom AURA Server")

    server = create_server(config)

    assert server.config.name == "Custom AURA Server"


def test_get_server_status():
    server = AURAMCPServer()

    status = server.get_status()

    assert status["server_name"] == "AURA MCP Server"
    assert status["server_version"] == "1.0.0"
    assert status["server_type"] == "FastMCP"
    assert status["initialized"] is True