
from types import SimpleNamespace

import pytest

from aura.mcp.execution import (
    MCPToolExecutionResult,
    MCPToolExecutor,
)


def test_execution_result_creation():
    result = MCPToolExecutionResult(
        tool_name="add_numbers",
        arguments={"a": 10, "b": 20},
        content=("30",),
        is_error=False,
    )

    assert result.tool_name == "add_numbers"
    assert result.arguments == {"a": 10, "b": 20}
    assert result.content == ("30",)
    assert result.is_error is False


def test_convert_successful_tool_result():
    response = SimpleNamespace(
        content=[
            SimpleNamespace(text="30"),
        ],
        isError=False,
    )

    result = MCPToolExecutor._convert_result(
        "add_numbers",
        {"a": 10, "b": 20},
        response,
    )

    assert result.content == ("30",)
    assert result.is_error is False


def test_convert_error_tool_result():
    response = SimpleNamespace(
        content=[
            SimpleNamespace(text="Invalid input"),
        ],
        isError=True,
    )

    result = MCPToolExecutor._convert_result(
        "add_numbers",
        {"a": 10, "b": 20},
        response,
    )

    assert result.is_error is True
    assert result.content == ("Invalid input",)


def test_convert_multiple_content_blocks():
    response = SimpleNamespace(
        content=[
            SimpleNamespace(text="First result"),
            SimpleNamespace(text="Second result"),
        ],
        isError=False,
    )

    result = MCPToolExecutor._convert_result(
        "example_tool",
        {},
        response,
    )

    assert result.content == (
        "First result",
        "Second result",
    )


def test_empty_tool_name_is_rejected():
    executor = MCPToolExecutor(None)

    with pytest.raises(ValueError, match="Tool name cannot be empty"):
        import asyncio
        asyncio.run(executor.execute_tool("", {}))


def test_non_dictionary_arguments_are_rejected():
    executor = MCPToolExecutor(None)

    with pytest.raises(TypeError, match="Tool arguments must be a dictionary"):
        import asyncio
        asyncio.run(executor.execute_tool("add_numbers", []))


def test_execution_result_is_immutable():
    result = MCPToolExecutionResult(
        tool_name="greet_user",
        arguments={"name": "AURA"},
        content=("Hello AURA",),
        is_error=False,
    )

    with pytest.raises(AttributeError):
        result.tool_name = "changed"



from aura.tools.tool_result import ToolResultProcessor


def test_process_multiple_mcp_content_blocks():
    result = MCPToolExecutionResult(
        tool_name="example_tool",
        arguments={},
        content=("First result", "Second result"),
        is_error=False,
    )

    processed = ToolResultProcessor.process_mcp_result(result)

    assert processed.tool_name == "example_tool"
    assert processed.content == "First result\nSecond result"
    assert processed.is_error is False


def test_process_mcp_error_result():
    result = MCPToolExecutionResult(
        tool_name="failing_tool",
        arguments={},
        content=("Invalid input",),
        is_error=True,
    )

    processed = ToolResultProcessor.process_mcp_result(result)

    assert processed.is_error is True
    assert processed.content == "Invalid input"


def test_process_mcp_result_rejects_invalid_input():
    with pytest.raises(TypeError, match="MCPToolExecutionResult"):
        ToolResultProcessor.process_mcp_result("invalid")



def test_execution_result_rejects_invalid_content():
    with pytest.raises(TypeError, match="content must be a tuple"):
        MCPToolExecutionResult(
            tool_name="add_numbers",
            arguments={},
            content="30",
            is_error=False,
        )


def test_execution_result_rejects_invalid_error_flag():
    with pytest.raises(TypeError, match="is_error must be a boolean"):
        MCPToolExecutionResult(
            tool_name="add_numbers",
            arguments={},
            content=("30",),
            is_error="false",
        )


def test_execution_result_rejects_non_string_content_item():
    with pytest.raises(TypeError, match="Every content item"):
        MCPToolExecutionResult(
            tool_name="add_numbers",
            arguments={},
            content=(30,),
            is_error=False,
        )

