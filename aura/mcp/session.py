from dataclasses import dataclass
from enum import Enum
from uuid import uuid4


class MCPSessionState(Enum):
    CREATED = "created"
    ACTIVE = "active"
    CLOSED = "closed"


@dataclass(frozen=True)
class MCPSessionConfig:
    client_name: str = "AURA MCP Client"
    session_timeout: int = 60

    def __post_init__(self):
        if not self.client_name.strip():
            raise ValueError("Client name cannot be empty")

        if self.session_timeout <= 0:
            raise ValueError("Session timeout must be positive")


class MCPSession:
    def __init__(self, config: MCPSessionConfig | None = None):
        self.config = config or MCPSessionConfig()
        self.session_id = str(uuid4())
        self.state = MCPSessionState.CREATED
        self.request_count = 0

    def start(self):
        if self.state == MCPSessionState.CLOSED:
            raise RuntimeError("Cannot start a closed session")

        self.state = MCPSessionState.ACTIVE
        return self.get_status()

    def record_request(self):
        if self.state != MCPSessionState.ACTIVE:
            raise RuntimeError("Session must be active to record requests")

        self.request_count += 1
        return self.request_count

    def close(self):
        self.state = MCPSessionState.CLOSED
        return self.get_status()

    def is_active(self):
        return self.state == MCPSessionState.ACTIVE

    def get_status(self):
        return {
            "session_id": self.session_id,
            "client_name": self.config.client_name,
            "state": self.state.value,
            "active": self.is_active(),
            "request_count": self.request_count,
        }