
from typing import Any, Callable

from aura.tools.tool_result import ToolResult, ToolResultProcessor


class ToolCondition:
    """Defines a condition based on a previous tool result."""

    def __init__(
        self,
        result_key: str,
        operator: str,
        expected_value: Any,
    ):
        if not result_key or not result_key.strip():
            raise ValueError("Result key cannot be empty.")

        allowed_operators = {
            "equals",
            "not_equals",
            "greater_than",
            "less_than",
            "contains",
        }

        if operator not in allowed_operators:
            raise ValueError("Unsupported condition operator.")

        self.result_key = result_key
        self.operator = operator
        self.expected_value = expected_value

    def evaluate(self, previous_result: ToolResult) -> bool:
        if not isinstance(previous_result, ToolResult):
            raise TypeError("Expected a ToolResult.")

        if previous_result.is_error:
            return False

        import json

        try:
            data = json.loads(previous_result.content)
        except (json.JSONDecodeError, TypeError):
            data = previous_result.content

        if isinstance(data, dict):
            actual_value = data.get(self.result_key)
        else:
            actual_value = data

        if self.operator == "equals":
            return actual_value == self.expected_value

        if self.operator == "not_equals":
            return actual_value != self.expected_value

        if self.operator == "greater_than":
            return actual_value is not None and actual_value > self.expected_value

        if self.operator == "less_than":
            return actual_value is not None and actual_value < self.expected_value

        if self.operator == "contains":
            return (
                actual_value is not None
                and self.expected_value in actual_value
            )

        return False


class ConditionalToolWorkflow:
    """Executes a tool only when its condition is satisfied."""

    def __init__(
        self,
        tool_runner: Callable[[str, dict[str, Any]], Any],
    ):
        if not callable(tool_runner):
            raise TypeError("Tool runner must be callable.")

        self.tool_runner = tool_runner

    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        condition: ToolCondition,
        previous_result: ToolResult,
    ) -> ToolResult | None:

        if not tool_name or not tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        if not isinstance(condition, ToolCondition):
            raise TypeError("Expected a ToolCondition.")

        should_execute = condition.evaluate(previous_result)

        if not should_execute:
            return None

        try:
            result = self.tool_runner(tool_name, arguments)

            return ToolResultProcessor.process(
                tool_name=tool_name,
                result=result,
            )

        except Exception as exc:
            return ToolResultProcessor.process(
                tool_name=tool_name,
                error=exc,
            )
