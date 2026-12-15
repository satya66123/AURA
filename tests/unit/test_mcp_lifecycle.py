
import pytest

from aura.mcp.lifecycle import (
    MCPCommunicationLifecycle,
    MCPConnectionState,
)


def test_initial_state_is_disconnected():
    lifecycle = MCPCommunicationLifecycle()

    assert lifecycle.state == MCPConnectionState.DISCONNECTED


def test_initialization_lifecycle():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    assert lifecycle.state == MCPConnectionState.INITIALIZING

    lifecycle.complete_initialization()
    assert lifecycle.state == MCPConnectionState.INITIALIZED


def test_request_lifecycle():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    lifecycle.complete_initialization()
    lifecycle.start_request()

    assert lifecycle.state == MCPConnectionState.REQUESTING

    lifecycle.complete_request()

    assert lifecycle.state == MCPConnectionState.INITIALIZED


def test_close_lifecycle():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    lifecycle.complete_initialization()
    lifecycle.close()

    assert lifecycle.state == MCPConnectionState.CLOSED


def test_invalid_transition_is_rejected():
    lifecycle = MCPCommunicationLifecycle()

    with pytest.raises(ValueError, match="Invalid lifecycle transition"):
        lifecycle.start_request()


def test_closed_connection_cannot_restart():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    lifecycle.close()

    with pytest.raises(ValueError, match="Invalid lifecycle transition"):
        lifecycle.start_initialization()


def test_lifecycle_history():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    lifecycle.complete_initialization()
    lifecycle.start_request()
    lifecycle.complete_request()
    lifecycle.close()

    assert lifecycle.history == (
        MCPConnectionState.DISCONNECTED,
        MCPConnectionState.INITIALIZING,
        MCPConnectionState.INITIALIZED,
        MCPConnectionState.REQUESTING,
        MCPConnectionState.INITIALIZED,
        MCPConnectionState.CLOSED,
    )


def test_lifecycle_summary():
    lifecycle = MCPCommunicationLifecycle()

    lifecycle.start_initialization()
    lifecycle.complete_initialization()

    summary = lifecycle.get_lifecycle_summary()

    assert summary["current_state"] == "initialized"
    assert summary["history"] == [
        "disconnected",
        "initializing",
        "initialized",
    ]
