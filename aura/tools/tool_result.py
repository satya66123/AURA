
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ToolResult:
    tool_name: str
    content: str
    is_error: bool = False

    def __post_init__(self):
        if not isinstance(self.tool_name, str) or not self.tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(self.content, str):
            raise TypeError("Tool result content must be a string.")

        if not isinstance(self.is_error, bool):
            raise TypeError("is_error must be a boolean.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool_name": self.tool_name,
            "content": self.content,
            "is_error": self.is_error,
        }


class ToolResultProcessor:

    @staticmethod
    def process(
        tool_name: str,
        result: Any = None,
        error: Exception | str | None = None,
    ) -> ToolResult:

        if not isinstance(tool_name, str) or not tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if error is not None:
            return ToolResult(
                tool_name=tool_name,
                content=str(error),
                is_error=True,
            )

        if isinstance(result, str):
            content = result
        else:
            try:
                content = json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str,
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    "Unable to serialize tool result."
                ) from exc

        return ToolResult(
            tool_name=tool_name,
            content=content,
            is_error=False,
        )

    @staticmethod
    def process_mcp_result(result: Any) -> ToolResult:
        from aura.mcp.execution import MCPToolExecutionResult

        if not isinstance(result, MCPToolExecutionResult):
            raise TypeError("Expected an MCPToolExecutionResult.")

        content = "\n".join(result.content)

        return ToolResult(
            tool_name=result.tool_name,
            content=content,
            is_error=result.is_error,
        )


