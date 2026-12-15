from dataclasses import dataclass
from enum import Enum


class MCPClientState(Enum):
    NOT_INITIALIZED = "not_initialized"
    INITIALIZED = "initialized"
    CLOSED = "closed"


@dataclass(frozen=True)
class MCPClientConfig:
    client_name: str = "AURA MCP Client"
    client_version: str = "1.0.0"

    def __post_init__(self):
        if not self.client_name.strip():
            raise ValueError("Client name cannot be empty")

        if not self.client_version.strip():
            raise ValueError("Client version cannot be empty")


class MCPClient:
    def __init__(self, config: MCPClientConfig | None = None):
        self.config = config or MCPClientConfig()
        self.state = MCPClientState.NOT_INITIALIZED

    def initialize(self):
        if self.state == MCPClientState.CLOSED:
            raise RuntimeError("Cannot initialize a closed MCP client")

        if self.state == MCPClientState.INITIALIZED:
            return self

        self.state = MCPClientState.INITIALIZED
        return self

    def close(self):
        self.state = MCPClientState.CLOSED

    def is_initialized(self):
        return self.state == MCPClientState.INITIALIZED

    def get_status(self):
        return {
            "client_name": self.config.client_name,
            "client_version": self.config.client_version,
            "state": self.state.value,
            "initialized": self.is_initialized(),
        }