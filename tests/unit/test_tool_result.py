import pytest

from aura.tools.tool_result import (
    ToolResult,
    ToolResultProcessor,
)


def test_process_string_result():
    result = ToolResultProcessor.process("greet_user", "Hello AURA")

    assert result.tool_name == "greet_user"
    assert result.content == "Hello AURA"
    assert result.is_error is False


def test_process_dictionary_result():
    result = ToolResultProcessor.process(
        "add_numbers",
        {"result": 30},
    )

    assert result.content == '{"result": 30}'
    assert result.is_error is False


def test_process_list_result():
    result = ToolResultProcessor.process(
        "get_items",
        ["Python", "MCP"],
    )

    assert result.content == '["Python", "MCP"]'


def test_process_none_result():
    result = ToolResultProcessor.process("empty_tool")

    assert result.content == "null"
    assert result.is_error is False


def test_process_exception():
    result = ToolResultProcessor.process(
        "failing_tool",
        error=RuntimeError("Execution failed"),
    )

    assert result.content == "Execution failed"
    assert result.is_error is True


def test_process_string_error():
    result = ToolResultProcessor.process(
        "failing_tool",
        error="Invalid input",
    )

    assert result.content == "Invalid input"
    assert result.is_error is True


def test_reject_empty_tool_name():
    with pytest.raises(ValueError):
        ToolResultProcessor.process("")


def test_tool_result_to_dict():
    result = ToolResult(
        tool_name="greet_user",
        content="Hello AURA",
    )

    assert result.to_dict() == {
        "tool_name": "greet_user",
        "content": "Hello AURA",
        "is_error": False,
    }


def test_tool_result_rejects_empty_name():
    with pytest.raises(ValueError):
        ToolResult(tool_name="", content="Hello")


def test_tool_result_rejects_non_string_content():
    with pytest.raises(TypeError):
        ToolResult(
            tool_name="test_tool",
            content=123,
        )


def test_tool_result_rejects_non_boolean_error_flag():
    with pytest.raises(TypeError):
        ToolResult(
            tool_name="test_tool",
            content="Result",
            is_error="false",
        )