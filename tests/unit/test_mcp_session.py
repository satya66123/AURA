import pytest

from aura.mcp.session import (
    MCPSession,
    MCPSessionConfig,
    MCPSessionState,
)


def create_session():
    return MCPSession(
        MCPSessionConfig(
            client_name="AURA Test Client",
            session_timeout=120,
        )
    )


def test_default_session_configuration():
    session = MCPSession()

    assert session.config.client_name == "AURA MCP Client"
    assert session.config.session_timeout == 60


def test_custom_session_configuration():
    session = create_session()

    assert session.config.client_name == "AURA Test Client"
    assert session.config.session_timeout == 120


def test_empty_client_name():
    with pytest.raises(ValueError):
        MCPSessionConfig(client_name="")


def test_invalid_session_timeout():
    with pytest.raises(ValueError):
        MCPSessionConfig(session_timeout=0)


def test_session_has_unique_id():
    first = create_session()
    second = create_session()

    assert first.session_id != second.session_id


def test_initial_session_state():
    session = create_session()

    assert session.state == MCPSessionState.CREATED


def test_start_session():
    session = create_session()

    result = session.start()

    assert session.is_active()
    assert result["state"] == "active"


def test_record_request():
    session = create_session()
    session.start()

    result = session.record_request()

    assert result == 1
    assert session.request_count == 1


def test_record_multiple_requests():
    session = create_session()
    session.start()

    session.record_request()
    session.record_request()
    session.record_request()

    assert session.request_count == 3


def test_cannot_record_request_before_start():
    session = create_session()

    with pytest.raises(RuntimeError):
        session.record_request()


def test_close_session():
    session = create_session()
    session.start()

    result = session.close()

    assert session.state == MCPSessionState.CLOSED
    assert result["active"] is False


def test_cannot_restart_closed_session():
    session = create_session()
    session.start()
    session.close()

    with pytest.raises(RuntimeError):
        session.start()


def test_get_session_status():
    session = create_session()
    session.start()
    session.record_request()

    status = session.get_status()

    assert status["client_name"] == "AURA Test Client"
    assert status["state"] == "active"
    assert status["active"] is True
    assert status["request_count"] == 1