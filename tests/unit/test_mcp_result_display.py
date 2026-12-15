
import pytest

from aura.mcp.execution import MCPToolExecutionResult
from aura.mcp.result_display import MCPToolResultFormatter


def test_format_successful_result():
    result = MCPToolExecutionResult(
        tool_name="add_numbers",
        arguments={"a": 10, "b": 20},
        content=("30.0",),
        is_error=False,
    )

    formatted = MCPToolResultFormatter.format_result(result)

    assert "Tool: add_numbers" in formatted
    assert "Arguments:" in formatted
    assert "Status: SUCCESS" in formatted
    assert "30.0" in formatted


def test_format_error_result():
    result = MCPToolExecutionResult(
        tool_name="unknown_tool",
        arguments={},
        content=("Tool not found",),
        is_error=True,
    )

    formatted = MCPToolResultFormatter.format_result(result)

    assert "Status: ERROR" in formatted
    assert "Tool not found" in formatted


def test_format_multiple_output_blocks():
    result = MCPToolExecutionResult(
        tool_name="sample_tool",
        arguments={},
        content=("First output", "Second output"),
        is_error=False,
    )

    formatted = MCPToolResultFormatter.format_result(result)

    assert "First output" in formatted
    assert "Second output" in formatted


def test_format_empty_output():
    result = MCPToolExecutionResult(
        tool_name="empty_tool",
        arguments={},
        content=(),
        is_error=False,
    )

    formatted = MCPToolResultFormatter.format_result(result)

    assert "No output returned." in formatted


def test_formatter_returns_string():
    result = MCPToolExecutionResult(
        tool_name="greet_user",
        arguments={"name": "AURA"},
        content=("Hello, AURA!",),
        is_error=False,
    )

    formatted = MCPToolResultFormatter.format_result(result)

    assert isinstance(formatted, str)
