
"""Educational model of the MCP communication lifecycle."""

from enum import Enum


class MCPConnectionState(Enum):
    DISCONNECTED = "disconnected"
    INITIALIZING = "initializing"
    INITIALIZED = "initialized"
    REQUESTING = "requesting"
    CLOSED = "closed"


class MCPCommunicationLifecycle:
    """Tracks the stages of an MCP client communication session."""

    ALLOWED_TRANSITIONS = {
        MCPConnectionState.DISCONNECTED: {
            MCPConnectionState.INITIALIZING,
        },
        MCPConnectionState.INITIALIZING: {
            MCPConnectionState.INITIALIZED,
            MCPConnectionState.CLOSED,
        },
        MCPConnectionState.INITIALIZED: {
            MCPConnectionState.REQUESTING,
            MCPConnectionState.CLOSED,
        },
        MCPConnectionState.REQUESTING: {
            MCPConnectionState.INITIALIZED,
            MCPConnectionState.CLOSED,
        },
        MCPConnectionState.CLOSED: set(),
    }

    def __init__(self):
        self._state = MCPConnectionState.DISCONNECTED
        self._history = [self._state]

    @property
    def state(self) -> MCPConnectionState:
        return self._state

    @property
    def history(self) -> tuple[MCPConnectionState, ...]:
        return tuple(self._history)

    def transition(self, new_state: MCPConnectionState) -> None:
        """Move to a valid next state."""

        allowed = self.ALLOWED_TRANSITIONS[self._state]

        if new_state not in allowed:
            raise ValueError(
                f"Invalid lifecycle transition: "
                f"{self._state.value} -> {new_state.value}"
            )

        self._state = new_state
        self._history.append(new_state)

    def start_initialization(self) -> None:
        self.transition(MCPConnectionState.INITIALIZING)

    def complete_initialization(self) -> None:
        self.transition(MCPConnectionState.INITIALIZED)

    def start_request(self) -> None:
        self.transition(MCPConnectionState.REQUESTING)

    def complete_request(self) -> None:
        self.transition(MCPConnectionState.INITIALIZED)

    def close(self) -> None:
        self.transition(MCPConnectionState.CLOSED)

    def get_lifecycle_summary(self) -> dict:
        return {
            "current_state": self.state.value,
            "history": [state.value for state in self.history],
        }
