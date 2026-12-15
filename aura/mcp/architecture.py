
"""Basic educational representation of MCP architecture."""

from dataclasses import dataclass

from aura.mcp.constants import (
    MCP_PROTOCOL_NAME,
    MCP_ROLES,
    MCP_CAPABILITIES,
    MCP_TRANSPORTS,
)


@dataclass(frozen=True)
class MCPArchitecture:
    """Describes the main participants in MCP."""

    protocol_name: str = MCP_PROTOCOL_NAME

    host: str = "AURA Application"

    client: str = "AURA MCP Client"

    server: str = "External MCP Server"

    @staticmethod
    def get_roles() -> tuple[str, ...]:
        return MCP_ROLES

    @staticmethod
    def get_capabilities() -> tuple[str, ...]:
        return MCP_CAPABILITIES

    @staticmethod
    def get_transports() -> tuple[str, ...]:
        return MCP_TRANSPORTS

    def get_architecture(self) -> dict:
        return {
            "protocol": self.protocol_name,
            "host": self.host,
            "client": self.client,
            "server": self.server,
            "roles": list(self.get_roles()),
            "capabilities": list(self.get_capabilities()),
            "transports": list(self.get_transports()),
        }
