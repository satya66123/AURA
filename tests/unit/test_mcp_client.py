import pytest

from aura.mcp.client import (
    MCPClient,
    MCPClientConfig,
    MCPClientState,
)


def test_default_client_configuration():
    client = MCPClient()

    assert client.config.client_name == "AURA MCP Client"
    assert client.config.client_version == "1.0.0"


def test_custom_client_configuration():
    config = MCPClientConfig("Test Client", "2.0.0")

    client = MCPClient(config)

    assert client.config == config


def test_empty_client_name():
    with pytest.raises(ValueError):
        MCPClientConfig(client_name="")


def test_empty_client_version():
    with pytest.raises(ValueError):
        MCPClientConfig(client_version="")


def test_initial_client_state():
    client = MCPClient()

    assert client.state == MCPClientState.NOT_INITIALIZED


def test_initialize_client():
    client = MCPClient()

    result = client.initialize()

    assert result is client
    assert client.is_initialized()


def test_initialize_multiple_times():
    client = MCPClient()

    client.initialize()
    client.initialize()

    assert client.is_initialized()


def test_close_client():
    client = MCPClient()

    client.initialize()
    client.close()

    assert client.state == MCPClientState.CLOSED


def test_cannot_initialize_closed_client():
    client = MCPClient()

    client.close()

    with pytest.raises(RuntimeError):
        client.initialize()


def test_get_client_status():
    client = MCPClient()
    client.initialize()

    status = client.get_status()

    assert status["client_name"] == "AURA MCP Client"
    assert status["initialized"] is True
    assert status["state"] == "initialized"