
from typing import Any, Callable

from aura.tools.tool_result import ToolResult, ToolResultProcessor
from aura.tools.tool_selection import ToolSelectionResult


class SequentialToolWorkflow:
    """Executes selected tools sequentially."""

    def __init__(
        self,
        tool_runner: Callable[[str, dict[str, Any]], Any],
    ):
        if not callable(tool_runner):
            raise TypeError("Tool runner must be callable.")

        self.tool_runner = tool_runner

    def execute(
        self,
        selection: ToolSelectionResult,
    ) -> tuple[ToolResult, ...]:

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError("Expected a ToolSelectionResult.")

        results = []

        for tool_call in selection.tool_calls:
            try:
                raw_result = self.tool_runner(
                    tool_call.name,
                    tool_call.arguments,
                )

                result = ToolResultProcessor.process(
                    tool_name=tool_call.name,
                    result=raw_result,
                )

            except Exception as exc:
                result = ToolResultProcessor.process(
                    tool_name=tool_call.name,
                    error=exc,
                )

            results.append(result)

            if result.is_error:
                break

        return tuple(results)
