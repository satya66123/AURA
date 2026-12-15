
import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from aura.ui import mcp_management_page
from aura.mcp.client import MCPClientState
from aura.mcp.connection import MCPConnectionStatus
from aura.mcp.lifecycle import MCPConnectionState
from aura.mcp.session import MCPSessionState


class MockSessionState(dict):
    """Mock Streamlit session state with attribute access."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None

    def __setattr__(self, name, value):
        self[name] = value


@pytest.fixture
def mock_streamlit(monkeypatch):
    """Configure mock Streamlit."""

    mock_st = MagicMock()
    mock_st.session_state = MockSessionState()

    mock_st.columns.side_effect = lambda count: [
        MagicMock() for _ in range(count)
    ]

    monkeypatch.setattr(
        mcp_management_page,
        "st",
        mock_st,
    )

    return mock_st


@pytest.fixture
def initialized_management(mock_streamlit):
    """Initialize actual existing MCP objects."""

    mcp_management_page.initialize_mcp_management()

    return mock_streamlit.session_state


def test_initialize_mcp_management(mock_streamlit):
    mcp_management_page.initialize_mcp_management()

    assert "mcp_client" in mock_streamlit.session_state
    assert "mcp_server" in mock_streamlit.session_state
    assert "mcp_connection" in mock_streamlit.session_state
    assert "mcp_lifecycle" in mock_streamlit.session_state
    assert "mcp_session" in mock_streamlit.session_state
    assert "mcp_default_tools" in mock_streamlit.session_state


def test_initialize_mcp_management_preserves_existing_objects(
    mock_streamlit,
):
    existing_client = MagicMock()
    existing_server = MagicMock()

    mock_streamlit.session_state.mcp_client = existing_client
    mock_streamlit.session_state.mcp_server = existing_server

    mcp_management_page.initialize_mcp_management()

    assert mock_streamlit.session_state.mcp_client is existing_client
    assert mock_streamlit.session_state.mcp_server is existing_server


def test_initialize_registers_default_tools(initialized_management):
    server = initialized_management.mcp_server

    tools = asyncio.run(server.list_tools())
    tool_names = [tool.name for tool in tools]

    assert "add_numbers" in tool_names
    assert "greet_user" in tool_names


def test_render_mcp_client_information(mock_streamlit):
    mock_streamlit.session_state.mcp_client = MagicMock()

    mock_streamlit.session_state.mcp_client.get_status.return_value = {
        "client_name": "AURA MCP Client",
        "client_version": "1.0.0",
        "state": "not_initialized",
        "initialized": False,
    }

    mcp_management_page.render_mcp_client_information()

    mock_streamlit.session_state.mcp_client.get_status.assert_called_once()
    mock_streamlit.subheader.assert_called_once_with("MCP Client")


def test_render_mcp_server_information(mock_streamlit):
    mock_streamlit.session_state.mcp_server = MagicMock()

    mock_streamlit.session_state.mcp_server.get_status.return_value = {
        "server_name": "AURA MCP Server",
        "server_version": "1.0.0",
        "server_type": "FastMCP",
        "initialized": True,
    }

    mcp_management_page.render_mcp_server_information()

    mock_streamlit.session_state.mcp_server.get_status.assert_called_once()
    mock_streamlit.subheader.assert_called_once_with("MCP Server")


def test_render_mcp_connection_status(mock_streamlit):
    mock_streamlit.session_state.mcp_connection = MagicMock()

    mock_streamlit.session_state.mcp_connection.get_status.return_value = {
        "server_name": "AURA MCP Server",
        "status": "disconnected",
        "connected": False,
        "error_message": None,
    }

    mcp_management_page.render_mcp_connection_status()

    mock_streamlit.session_state.mcp_connection.get_status.assert_called_once()
    mock_streamlit.subheader.assert_called_once_with(
        "MCP Connection Status"
    )


def test_render_mcp_lifecycle_status(mock_streamlit):
    mock_streamlit.session_state.mcp_lifecycle = MagicMock()

    mock_streamlit.session_state.mcp_lifecycle.get_lifecycle_summary.return_value = {
        "current_state": "disconnected",
        "history": ["disconnected"],
    }

    mcp_management_page.render_mcp_lifecycle_status()

    mock_streamlit.session_state.mcp_lifecycle.get_lifecycle_summary.assert_called_once()


def test_render_mcp_session_status(mock_streamlit):
    mock_session = MagicMock()

    mock_session.get_status.return_value = {
        "session_id": "test-session",
        "client_name": "AURA MCP Client",
        "state": "created",
        "active": False,
        "request_count": 0,
    }

    mock_session.config.session_timeout = 60
    mock_streamlit.session_state.mcp_session = mock_session

    mcp_management_page.render_mcp_session_status()

    mock_session.get_status.assert_called_once()
    mock_streamlit.subheader.assert_called_once_with("MCP Session")


def test_render_mcp_management_page(mock_streamlit):
    mcp_management_page.render_mcp_management_page()

    assert "mcp_client" in mock_streamlit.session_state
    assert "mcp_server" in mock_streamlit.session_state
    assert "mcp_connection" in mock_streamlit.session_state
    assert "mcp_lifecycle" in mock_streamlit.session_state
    assert "mcp_session" in mock_streamlit.session_state

    mock_streamlit.title.assert_called_once_with(
        "MCP Server Management"
    )


# ---------------------------------------------------------
# Phase 4.1.3.3 - Lifecycle Control Tests
# ---------------------------------------------------------

def test_initialize_mcp_client(initialized_management):
    mcp_management_page.initialize_mcp_client()

    assert (
        initialized_management.mcp_client.state
        == MCPClientState.INITIALIZED
    )


def test_close_mcp_client(initialized_management):
    initialized_management.mcp_client.initialize()

    mcp_management_page.close_mcp_client()

    assert (
        initialized_management.mcp_client.state
        == MCPClientState.CLOSED
    )


def test_start_mcp_connection(initialized_management):
    mcp_management_page.start_mcp_connection()

    assert (
        initialized_management.mcp_connection.status
        == MCPConnectionStatus.CONNECTING
    )


def test_disconnect_mcp_connection(initialized_management):
    initialized_management.mcp_connection.start_connection()

    mcp_management_page.disconnect_mcp_connection()

    assert (
        initialized_management.mcp_connection.status
        == MCPConnectionStatus.DISCONNECTED
    )


def test_mcp_lifecycle_transitions(initialized_management):
    lifecycle = initialized_management.mcp_lifecycle

    mcp_management_page.start_mcp_lifecycle_initialization()
    assert lifecycle.state == MCPConnectionState.INITIALIZING

    mcp_management_page.complete_mcp_lifecycle_initialization()
    assert lifecycle.state == MCPConnectionState.INITIALIZED

    mcp_management_page.start_mcp_lifecycle_request()
    assert lifecycle.state == MCPConnectionState.REQUESTING

    mcp_management_page.complete_mcp_lifecycle_request()
    assert lifecycle.state == MCPConnectionState.INITIALIZED

    mcp_management_page.close_mcp_lifecycle()
    assert lifecycle.state == MCPConnectionState.CLOSED


def test_start_mcp_session(initialized_management):
    mcp_management_page.start_mcp_session()

    assert (
        initialized_management.mcp_session.state
        == MCPSessionState.ACTIVE
    )


def test_close_mcp_session(initialized_management):
    initialized_management.mcp_session.start()

    mcp_management_page.close_mcp_session()

    assert (
        initialized_management.mcp_session.state
        == MCPSessionState.CLOSED
    )


def test_execute_lifecycle_action_success(mock_streamlit):
    action = MagicMock()

    mcp_management_page.execute_lifecycle_action(
        action,
        "Operation completed.",
    )

    action.assert_called_once()
    mock_streamlit.success.assert_called_once_with(
        "Operation completed."
    )
    mock_streamlit.rerun.assert_called_once()


def test_execute_lifecycle_action_handles_invalid_transition(
    mock_streamlit,
):
    def invalid_action():
        raise ValueError("Invalid lifecycle transition")

    mcp_management_page.execute_lifecycle_action(
        invalid_action,
        "Operation completed.",
    )

    mock_streamlit.error.assert_called_once_with(
        "Invalid lifecycle transition"
    )

    mock_streamlit.rerun.assert_not_called()


# ---------------------------------------------------------
# Phase 4.1.3.4 - MCP Capabilities and Tools Display Tests
# ---------------------------------------------------------

def test_render_mcp_capabilities_displays_registered_tools(
    mock_streamlit,
):
    mock_server = MagicMock()

    mock_server.list_tools = AsyncMock(
        return_value=[
            {
                "name": "add_numbers",
                "description": "Add two numbers.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "number"},
                        "b": {"type": "number"},
                    },
                    "required": ["a", "b"],
                },
            }
        ]
    )

    mock_server.list_resources = AsyncMock(return_value=[])
    mock_server.list_prompts = AsyncMock(return_value=[])

    mock_streamlit.session_state.mcp_server = mock_server

    mcp_management_page.render_mcp_capabilities()

    mock_server.list_tools.assert_awaited_once()
    mock_server.list_resources.assert_awaited_once()
    mock_server.list_prompts.assert_awaited_once()

    mock_streamlit.metric.assert_any_call("Total Tools", 1)
    mock_streamlit.markdown.assert_any_call("**add_numbers**")
    mock_streamlit.json.assert_called_once()


def test_render_mcp_capabilities_displays_resources_and_prompts(
    mock_streamlit,
):
    mock_server = MagicMock()

    mock_server.list_tools = AsyncMock(return_value=[])

    mock_server.list_resources = AsyncMock(
        return_value=[
            {
                "name": "AURA Knowledge",
                "uri": "aura://knowledge",
                "description": "Knowledge resource.",
            }
        ]
    )

    mock_server.list_prompts = AsyncMock(
        return_value=[
            {
                "name": "summarize",
                "description": "Summarize content.",
            }
        ]
    )

    mock_streamlit.session_state.mcp_server = mock_server

    mcp_management_page.render_mcp_capabilities()

    mock_streamlit.metric.assert_any_call("Total Resources", 1)
    mock_streamlit.metric.assert_any_call("Total Prompts", 1)

    mock_streamlit.markdown.assert_any_call("**AURA Knowledge**")
    mock_streamlit.markdown.assert_any_call("**summarize**")


def test_render_mcp_capabilities_handles_empty_lists(mock_streamlit):
    mock_server = MagicMock()

    mock_server.list_tools = AsyncMock(return_value=[])
    mock_server.list_resources = AsyncMock(return_value=[])
    mock_server.list_prompts = AsyncMock(return_value=[])

    mock_streamlit.session_state.mcp_server = mock_server

    mcp_management_page.render_mcp_capabilities()

    mock_streamlit.info.assert_any_call(
        "No tools are currently registered."
    )
    mock_streamlit.info.assert_any_call(
        "No resources are currently registered."
    )
    mock_streamlit.info.assert_any_call(
        "No prompts are currently registered."
    )


def test_render_mcp_capabilities_handles_listing_error(mock_streamlit):
    mock_server = MagicMock()

    async def failing_list_tools():
        raise RuntimeError("MCP listing failed")

    mock_server.list_tools = failing_list_tools
    mock_server.list_resources = AsyncMock(return_value=[])
    mock_server.list_prompts = AsyncMock(return_value=[])

    mock_streamlit.session_state.mcp_server = mock_server

    mcp_management_page.render_mcp_capabilities()

    mock_streamlit.error.assert_called_once_with(
        "Unable to retrieve MCP capabilities: MCP listing failed"
    )


def test_get_value_supports_dictionary_and_object():
    class SampleCapability:
        name = "sample_tool"

    assert (
        mcp_management_page._get_value(
            {"name": "dictionary_tool"},
            "name",
        )
        == "dictionary_tool"
    )

    assert (
        mcp_management_page._get_value(
            SampleCapability(),
            "name",
        )
        == "sample_tool"
    )

    assert (
        mcp_management_page._get_value(
            {},
            "missing",
            "default",
        )
        == "default"
    )
