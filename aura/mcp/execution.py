
from dataclasses import dataclass
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@dataclass(frozen=True)
class MCPToolExecutionResult:
    tool_name: str
    arguments: dict[str, Any]
    content: tuple[str, ...]
    is_error: bool

    def __post_init__(self):
        if not isinstance(self.tool_name, str) or not self.tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(self.arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        if not isinstance(self.content, tuple):
            raise TypeError("Tool content must be a tuple.")

        if not all(isinstance(item, str) for item in self.content):
            raise TypeError("Every content item must be a string.")

        if not isinstance(self.is_error, bool):
            raise TypeError("is_error must be a boolean.")


class MCPToolExecutor:
    def __init__(self, server_parameters: StdioServerParameters):
        self.server_parameters = server_parameters

    @staticmethod
    def _convert_result(
        tool_name: str,
        arguments: dict[str, Any],
        response: Any,
    ) -> MCPToolExecutionResult:
        content = tuple(
            getattr(block, "text", str(block))
            for block in response.content
        )

        return MCPToolExecutionResult(
            tool_name=tool_name,
            arguments=arguments.copy(),
            content=content,
            is_error=getattr(response, "isError", False),
        )

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> MCPToolExecutionResult:
        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        async with stdio_client(self.server_parameters) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                response = await session.call_tool(
                    tool_name,
                    arguments=arguments,
                )

                return self._convert_result(
                    tool_name,
                    arguments,
                    response,
                )
