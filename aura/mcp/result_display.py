
from aura.mcp.execution import MCPToolExecutionResult


class MCPToolResultFormatter:
    """Formats MCP tool execution results for readable display."""

    @staticmethod
    def format_result(result: MCPToolExecutionResult) -> str:
        status = "ERROR" if result.is_error else "SUCCESS"

        lines = [
            f"Tool: {result.tool_name}",
            f"Arguments: {result.arguments}",
            f"Status: {status}",
            "Output:",
        ]

        if result.content:
            lines.extend(result.content)
        else:
            lines.append("No output returned.")

        return "\n".join(lines)
