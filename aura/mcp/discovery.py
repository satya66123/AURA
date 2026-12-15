
from dataclasses import dataclass, field
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client



@dataclass(frozen=True)
class DiscoveredMCPTool:
    name: str
    description: str
    input_schema: dict[str, Any] = field(default_factory=dict)
    required_parameters: tuple[str, ...] = ()
    parameter_types: dict[str, str] = field(default_factory=dict)



class MCPToolDiscovery:
    def __init__(self, server_parameters: StdioServerParameters):
        self.server_parameters = server_parameters

    @staticmethod
    def _convert_tool(tool: Any) -> DiscoveredMCPTool:
        schema = tool.inputSchema or {}
        properties = schema.get("properties", {})
        required = tuple(schema.get("required", []))

        parameter_types = {
            name: details.get("type", "unknown")
            for name, details in properties.items()
        }

        return DiscoveredMCPTool(
            name=tool.name,
            description=tool.description or "",
            input_schema=schema,
            required_parameters=required,
            parameter_types=parameter_types,
        )

    async def discover_tools(self) -> list[DiscoveredMCPTool]:
        async with stdio_client(self.server_parameters) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                response = await session.list_tools()

                return [
                    self._convert_tool(tool)
                    for tool in response.tools
                ]
