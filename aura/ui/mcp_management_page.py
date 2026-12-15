
import asyncio

import streamlit as st

from aura.mcp.client import MCPClient
from aura.mcp.connection import (
    MCPServerConnection,
    MCPServerConfig as ConnectionServerConfig,
)
from aura.mcp.lifecycle import (
    MCPCommunicationLifecycle,
    MCPConnectionState,
)
from aura.mcp.session import MCPSession
from aura.mcp.server import AURAMCPServer
from aura.mcp.tools import register_default_tools


def initialize_mcp_management():
    """Initialize existing MCP management objects."""

    if "mcp_client" not in st.session_state:
        st.session_state.mcp_client = MCPClient()

    if "mcp_server" not in st.session_state:
        server = AURAMCPServer()
        registered_tools = register_default_tools(server)

        st.session_state.mcp_server = server
        st.session_state.mcp_default_tools = registered_tools

    if "mcp_connection" not in st.session_state:
        connection_config = ConnectionServerConfig(
            server_name="AURA MCP Server",
            command="not-configured",
        )
        st.session_state.mcp_connection = MCPServerConnection(
            connection_config
        )

    if "mcp_lifecycle" not in st.session_state:
        st.session_state.mcp_lifecycle = MCPCommunicationLifecycle()

    if "mcp_session" not in st.session_state:
        st.session_state.mcp_session = MCPSession()


def initialize_mcp_client():
    """Initialize the existing MCP client."""
    st.session_state.mcp_client.initialize()


def close_mcp_client():
    """Close the existing MCP client."""
    st.session_state.mcp_client.close()


def start_mcp_connection():
    """Start the existing connection-state tracker."""
    st.session_state.mcp_connection.start_connection()


def disconnect_mcp_connection():
    """Disconnect the existing connection-state tracker."""
    st.session_state.mcp_connection.disconnect()


def start_mcp_lifecycle_initialization():
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle.start_initialization()


def complete_mcp_lifecycle_initialization():
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle.complete_initialization()


def start_mcp_lifecycle_request():
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle.start_request()


def complete_mcp_lifecycle_request():
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle.complete_request()


def close_mcp_lifecycle():
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle.close()


def start_mcp_session():
    st.session_state.mcp_session.start()


def close_mcp_session():
    st.session_state.mcp_session.close()


def execute_lifecycle_action(action, success_message):
    """Execute an existing lifecycle operation safely."""

    try:
        action()
        st.success(success_message)
        st.rerun()

    except (RuntimeError, ValueError) as error:
        st.error(str(error))


def _get_value(item, field_name, default=None):
    """Read a field from either a dictionary or an object."""

    if isinstance(item, dict):
        return item.get(field_name, default)

    return getattr(item, field_name, default)


async def _get_server_capabilities(server):
    """Retrieve capabilities through existing FastMCP listing methods."""

    tools = await server.list_tools()
    resources = await server.list_resources()
    prompts = await server.list_prompts()

    return tools, resources, prompts


def render_mcp_capabilities():
    """Display tools, resources and prompts registered with FastMCP."""

    st.header("MCP Capabilities")

    st.caption(
        "These capabilities are listed from AURA's existing "
        "FastMCP server object. This is a local server listing, "
        "not dynamic discovery through an external MCP connection."
    )

    server = st.session_state.mcp_server

    try:
        tools, resources, prompts = asyncio.run(
            _get_server_capabilities(server)
        )

    except Exception as error:
        st.error(f"Unable to retrieve MCP capabilities: {error}")
        return

    st.subheader("Registered Tools")
    st.metric("Total Tools", len(tools))

    if tools:
        for tool in tools:
            name = _get_value(tool, "name", "Unnamed tool")
            description = _get_value(
                tool,
                "description",
                "No description available.",
            )
            input_schema = _get_value(
                tool,
                "inputSchema",
                _get_value(tool, "input_schema", {}),
            )

            st.markdown(f"**{name}**")
            st.write(description)
            st.caption("Input Schema")
            st.json(input_schema or {})

            st.divider()
    else:
        st.info("No tools are currently registered.")

    st.subheader("Registered Resources")
    st.metric("Total Resources", len(resources))

    if resources:
        for resource in resources:
            name = _get_value(resource, "name", "Unnamed resource")
            uri = _get_value(resource, "uri", "No URI available")
            description = _get_value(
                resource,
                "description",
                "No description available.",
            )

            st.markdown(f"**{name}**")
            st.write(f"URI: {uri}")
            st.write(description)
            st.divider()
    else:
        st.info("No resources are currently registered.")

    st.subheader("Registered Prompts")
    st.metric("Total Prompts", len(prompts))

    if prompts:
        for prompt in prompts:
            name = _get_value(prompt, "name", "Unnamed prompt")
            description = _get_value(
                prompt,
                "description",
                "No description available.",
            )

            st.markdown(f"**{name}**")
            st.write(description)
            st.divider()
    else:
        st.info("No prompts are currently registered.")


def render_mcp_client_information():
    """Display MCP client information."""

    client = st.session_state.mcp_client
    client_status = client.get_status()

    st.subheader("MCP Client")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Client Name", client_status["client_name"])

    with col2:
        st.metric("Client Version", client_status["client_version"])

    with col3:
        st.metric(
            "Client State",
            client_status["state"].replace("_", " ").title(),
        )


def render_mcp_server_information():
    """Display MCP server information."""

    server = st.session_state.mcp_server
    server_status = server.get_status()

    st.subheader("MCP Server")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Server Name", server_status["server_name"])

    with col2:
        st.metric("Server Version", server_status["server_version"])

    with col3:
        st.metric("Server Type", server_status["server_type"])

    st.info(
        "The server object is initialized. "
        "This does not indicate that an MCP transport "
        "connection is active."
    )


def render_mcp_connection_status():
    """Display the existing MCP connection state."""

    connection = st.session_state.mcp_connection
    connection_status = connection.get_status()

    st.subheader("MCP Connection Status")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Server", connection_status["server_name"])

    with col2:
        st.metric(
            "Connection State",
            connection_status["status"].title(),
        )

    if connection_status["error_message"]:
        st.error(connection_status["error_message"])
    else:
        st.caption(
            "This is the existing connection-state tracker. "
            "It does not establish a live transport connection."
        )


def render_mcp_lifecycle_status():
    """Display the existing MCP communication lifecycle."""

    lifecycle = st.session_state.mcp_lifecycle
    lifecycle_status = lifecycle.get_lifecycle_summary()

    st.subheader("MCP Communication Lifecycle")

    st.metric(
        "Current Lifecycle State",
        lifecycle_status["current_state"].title(),
    )

    st.write("Lifecycle History")
    st.write(
        " → ".join(
            state.title()
            for state in lifecycle_status["history"]
        )
    )


def render_mcp_session_status():
    """Display the existing MCP session status."""

    session = st.session_state.mcp_session
    session_status = session.get_status()

    st.subheader("MCP Session")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Session State", session_status["state"].title())

    with col2:
        st.metric("Request Count", session_status["request_count"])

    with col3:
        st.metric(
            "Session Timeout",
            f"{session.config.session_timeout} seconds",
        )

    st.caption(f"Session ID: {session_status['session_id']}")


def render_mcp_lifecycle_controls():
    """Render controls for existing MCP lifecycle objects."""

    st.header("MCP Lifecycle Controls")

    st.subheader("Client Controls")
    client = st.session_state.mcp_client

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Initialize MCP Client",
            disabled=client.is_initialized(),
            key="initialize_mcp_client",
        ):
            execute_lifecycle_action(
                initialize_mcp_client,
                "MCP client initialized.",
            )

    with col2:
        if st.button(
            "Close MCP Client",
            disabled=not client.is_initialized(),
            key="close_mcp_client",
        ):
            execute_lifecycle_action(
                close_mcp_client,
                "MCP client closed.",
            )

    st.divider()

    st.subheader("Connection Controls")
    connection = st.session_state.mcp_connection
    connection_status = connection.get_status()

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Start Connection State",
            disabled=connection_status["status"] in (
                "connecting",
                "connected",
            ),
            key="start_mcp_connection",
        ):
            execute_lifecycle_action(
                start_mcp_connection,
                "Connection state changed to CONNECTING.",
            )

    with col2:
        if st.button(
            "Disconnect",
            disabled=connection_status["status"] == "disconnected",
            key="disconnect_mcp_connection",
        ):
            execute_lifecycle_action(
                disconnect_mcp_connection,
                "Connection state changed to DISCONNECTED.",
            )

    st.caption(
        "These controls update the connection-state tracker only. "
        "They do not start or stop an MCP server process."
    )

    st.divider()

    st.subheader("Communication Lifecycle Controls")
    lifecycle = st.session_state.mcp_lifecycle
    lifecycle_state = lifecycle.state

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Start Initialization",
            disabled=(
                lifecycle_state != MCPConnectionState.DISCONNECTED
            ),
            key="start_lifecycle_initialization",
        ):
            execute_lifecycle_action(
                start_mcp_lifecycle_initialization,
                "Lifecycle initialization started.",
            )

    with col2:
        if st.button(
            "Complete Initialization",
            disabled=(
                lifecycle_state != MCPConnectionState.INITIALIZING
            ),
            key="complete_lifecycle_initialization",
        ):
            execute_lifecycle_action(
                complete_mcp_lifecycle_initialization,
                "Lifecycle initialization completed.",
            )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Start Request",
            disabled=(
                lifecycle_state != MCPConnectionState.INITIALIZED
            ),
            key="start_lifecycle_request",
        ):
            execute_lifecycle_action(
                start_mcp_lifecycle_request,
                "Lifecycle request started.",
            )

    with col2:
        if st.button(
            "Complete Request",
            disabled=(
                lifecycle_state != MCPConnectionState.REQUESTING
            ),
            key="complete_lifecycle_request",
        ):
            execute_lifecycle_action(
                complete_mcp_lifecycle_request,
                "Lifecycle request completed.",
            )

    if st.button(
        "Close Communication Lifecycle",
        disabled=(
            lifecycle_state not in (
                MCPConnectionState.INITIALIZING,
                MCPConnectionState.INITIALIZED,
                MCPConnectionState.REQUESTING,
            )
        ),
        key="close_mcp_lifecycle",
    ):
        execute_lifecycle_action(
            close_mcp_lifecycle,
            "Communication lifecycle closed.",
        )

    st.divider()

    st.subheader("Session Controls")
    session = st.session_state.mcp_session

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Start MCP Session",
            disabled=session.is_active(),
            key="start_mcp_session",
        ):
            execute_lifecycle_action(
                start_mcp_session,
                "MCP session started.",
            )

    with col2:
        if st.button(
            "Close MCP Session",
            disabled=not session.is_active(),
            key="close_mcp_session",
        ):
            execute_lifecycle_action(
                close_mcp_session,
                "MCP session closed.",
            )


def render_mcp_management_page():
    """Render the MCP server management interface."""

    initialize_mcp_management()

    st.title("MCP Server Management")

    st.caption(
        "Manage and inspect AURA's existing "
        "MCP client, server, connection and session states."
    )

    st.divider()
    render_mcp_client_information()

    st.divider()
    render_mcp_server_information()

    st.divider()
    render_mcp_capabilities()

    st.divider()
    render_mcp_connection_status()

    st.divider()
    render_mcp_lifecycle_status()

    st.divider()
    render_mcp_session_status()

    st.divider()
    render_mcp_lifecycle_controls()

    st.divider()
    st.subheader("Management Overview")

    st.write(
        "This interface uses AURA's existing MCP client, "
        "server, registered capabilities, connection, "
        "lifecycle and session classes."
    )
