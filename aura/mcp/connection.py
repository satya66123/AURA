from dataclasses import dataclass
from enum import Enum


class MCPConnectionStatus(Enum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    FAILED = "failed"


@dataclass(frozen=True)
class MCPServerConfig:
    server_name: str
    command: str
    args: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.server_name.strip():
            raise ValueError("Server name cannot be empty")

        if not self.command.strip():
            raise ValueError("Server command cannot be empty")


class MCPServerConnection:
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self.status = MCPConnectionStatus.DISCONNECTED
        self.error_message = None

    def start_connection(self):
        if self.status == MCPConnectionStatus.CONNECTED:
            return self.get_status()

        self.status = MCPConnectionStatus.CONNECTING
        self.error_message = None
        return self.get_status()

    def mark_connected(self):
        if self.status != MCPConnectionStatus.CONNECTING:
            raise RuntimeError("Connection must be connecting before marking connected")

        self.status = MCPConnectionStatus.CONNECTED
        return self.get_status()

    def mark_failed(self, error_message: str):
        if not error_message or not error_message.strip():
            raise ValueError("Error message cannot be empty")

        self.status = MCPConnectionStatus.FAILED
        self.error_message = error_message
        return self.get_status()

    def disconnect(self):
        self.status = MCPConnectionStatus.DISCONNECTED
        self.error_message = None
        return self.get_status()

    def is_connected(self):
        return self.status == MCPConnectionStatus.CONNECTED

    def get_status(self):
        return {
            "server_name": self.config.server_name,
            "status": self.status.value,
            "connected": self.is_connected(),
            "error_message": self.error_message,
        }