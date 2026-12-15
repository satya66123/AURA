
from dataclasses import dataclass

from aura.mcp.client import MCPClient


@dataclass(frozen=True)
class AgentConfig:
    """Basic configuration for an AI agent."""

    name: str
    description: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Agent name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Agent description cannot be empty.")


class AIAgent:
    """AI agent foundation with MCP client access."""

    def __init__(
        self,
        config: AgentConfig,
        mcp_client: MCPClient | None = None,
    ):
        self.config = config
        self.mcp_client = mcp_client

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def description(self) -> str:
        return self.config.description

    def connect_mcp_client(self, mcp_client: MCPClient):
        if not isinstance(mcp_client, MCPClient):
            raise TypeError("Expected an MCPClient instance.")

        if not mcp_client.is_initialized():
            raise RuntimeError("MCP client must be initialized first.")

        self.mcp_client = mcp_client
        return self.mcp_client

    def has_mcp_client(self) -> bool:
        return (
            self.mcp_client is not None
            and self.mcp_client.is_initialized()
        )

    def get_mcp_client(self) -> MCPClient:
        if self.mcp_client is None:
            raise RuntimeError("No MCP client is attached to this agent.")

        if not self.mcp_client.is_initialized():
            raise RuntimeError("MCP client is not initialized.")

        return self.mcp_client

    def get_status(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "status": "initialized",
            "mcp_connected": self.has_mcp_client(),
        }
