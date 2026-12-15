
from dataclasses import dataclass
from typing import Any

from aura.mcp.client import MCPClient


@dataclass(frozen=True)
class DiscoveredMCPTool:
    name: str
    description: str
    input_schema: dict[str, Any]

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(self.description, str):
            raise TypeError("Tool description must be a string.")

        if not isinstance(self.input_schema, dict):
            raise TypeError("Tool input schema must be a dictionary.")


class MCPToolDiscovery:

    def __init__(self, mcp_client: MCPClient):
        if not isinstance(mcp_client, MCPClient):
            raise TypeError("Expected an MCPClient instance.")

        if not mcp_client.is_initialized():
            raise RuntimeError("MCP client must be initialized first.")

        self.mcp_client = mcp_client

    def discover(self, tools: list[dict[str, Any]]) -> tuple[DiscoveredMCPTool, ...]:
        if not isinstance(tools, list):
            raise TypeError("Tools must be provided as a list.")

        discovered = []

        for tool in tools:
            if not isinstance(tool, dict):
                raise TypeError("Each tool must be a dictionary.")

            discovered.append(
                DiscoveredMCPTool(
                    name=tool.get("name", ""),
                    description=tool.get("description", ""),
                    input_schema=tool.get("inputSchema", {}),
                )
            )

        return tuple(discovered)
