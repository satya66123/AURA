import pytest

from aura.mcp.connection import (
    MCPConnectionStatus,
    MCPServerConfig,
    MCPServerConnection,
)


def create_connection():
    config = MCPServerConfig(
        server_name="AURA Demo Server",
        command="python",
        args=("server.py",),
    )
    return MCPServerConnection(config)


def test_default_server_configuration():
    connection = create_connection()

    assert connection.config.server_name == "AURA Demo Server"
    assert connection.config.command == "python"
    assert connection.config.args == ("server.py",)


def test_empty_server_name():
    with pytest.raises(ValueError):
        MCPServerConfig(server_name="", command="python")


def test_empty_server_command():
    with pytest.raises(ValueError):
        MCPServerConfig(server_name="Demo Server", command="")


def test_initial_connection_status():
    connection = create_connection()

    assert connection.status == MCPConnectionStatus.DISCONNECTED


def test_start_connection():
    connection = create_connection()

    result = connection.start_connection()

    assert connection.status == MCPConnectionStatus.CONNECTING
    assert result["status"] == "connecting"


def test_mark_connected():
    connection = create_connection()
    connection.start_connection()

    result = connection.mark_connected()

    assert connection.is_connected()
    assert result["connected"] is True


def test_cannot_mark_connected_without_starting():
    connection = create_connection()

    with pytest.raises(RuntimeError):
        connection.mark_connected()


def test_mark_connection_failed():
    connection = create_connection()
    connection.start_connection()

    result = connection.mark_failed("Server unavailable")

    assert connection.status == MCPConnectionStatus.FAILED
    assert result["error_message"] == "Server unavailable"


def test_empty_error_message():
    connection = create_connection()

    with pytest.raises(ValueError):
        connection.mark_failed("")


def test_disconnect_connection():
    connection = create_connection()
    connection.start_connection()
    connection.mark_connected()

    result = connection.disconnect()

    assert connection.status == MCPConnectionStatus.DISCONNECTED
    assert result["connected"] is False


def test_disconnect_clears_error():
    connection = create_connection()
    connection.start_connection()
    connection.mark_failed("Connection error")

    result = connection.disconnect()

    assert result["error_message"] is None


def test_get_connection_status():
    connection = create_connection()

    status = connection.get_status()

    assert status["server_name"] == "AURA Demo Server"
    assert status["status"] == "disconnected"
    assert status["connected"] is False


def test_start_connection_clears_previous_error():
    connection = create_connection()
    connection.start_connection()
    connection.mark_failed("Previous error")

    connection.start_connection()

    assert connection.error_message is None
    assert connection.status == MCPConnectionStatus.CONNECTING