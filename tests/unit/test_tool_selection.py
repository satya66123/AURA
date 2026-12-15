
import pytest

from aura.tools.tool_schema import ToolSchema
from aura.tools.tool_selection import (
    ToolCall,
    ToolSelectionParser,
)


@pytest.fixture
def add_tool():
    return ToolSchema(
        name="add_numbers",
        description="Add two numbers.",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["a", "b"],
        },
    )


def test_parse_valid_tool_call(add_tool):
    result = ToolSelectionParser.parse(
        {
            "tool_calls": [
                {
                    "name": "add_numbers",
                    "arguments": {"a": 25, "b": 35},
                }
            ],
            "content": None,
        },
        [add_tool],
    )

    assert result.has_tool_calls
    assert result.tool_calls[0] == ToolCall(
        name="add_numbers",
        arguments={"a": 25, "b": 35},
    )


def test_parse_normal_text_response(add_tool):
    result = ToolSelectionParser.parse(
        {
            "tool_calls": [],
            "content": "Hello from AURA!",
        },
        [add_tool],
    )

    assert not result.has_tool_calls
    assert result.content == "Hello from AURA!"


def test_parse_response_without_tool_calls(add_tool):
    result = ToolSelectionParser.parse(
        {"content": "No tool required."},
        [add_tool],
    )

    assert not result.has_tool_calls


def test_reject_non_dictionary_response(add_tool):
    with pytest.raises(TypeError):
        ToolSelectionParser.parse("invalid", [add_tool])


def test_reject_non_list_available_tools():
    with pytest.raises(TypeError):
        ToolSelectionParser.parse({}, "invalid")


def test_reject_non_list_tool_calls(add_tool):
    with pytest.raises(TypeError):
        ToolSelectionParser.parse(
            {"tool_calls": "invalid"},
            [add_tool],
        )


def test_reject_unknown_tool(add_tool):
    with pytest.raises(ValueError, match="Unknown tool"):
        ToolSelectionParser.parse(
            {
                "tool_calls": [
                    {
                        "name": "unknown_tool",
                        "arguments": {},
                    }
                ]
            },
            [add_tool],
        )


def test_reject_missing_required_arguments(add_tool):
    with pytest.raises(ValueError, match="Missing required"):
        ToolSelectionParser.parse(
            {
                "tool_calls": [
                    {
                        "name": "add_numbers",
                        "arguments": {"a": 25},
                    }
                ]
            },
            [add_tool],
        )


def test_reject_unexpected_arguments(add_tool):
    with pytest.raises(ValueError, match="Unexpected arguments"):
        ToolSelectionParser.parse(
            {
                "tool_calls": [
                    {
                        "name": "add_numbers",
                        "arguments": {
                            "a": 25,
                            "b": 35,
                            "c": 10,
                        },
                    }
                ]
            },
            [add_tool],
        )


def test_reject_non_dictionary_arguments(add_tool):
    with pytest.raises(TypeError):
        ToolSelectionParser.parse(
            {
                "tool_calls": [
                    {
                        "name": "add_numbers",
                        "arguments": "invalid",
                    }
                ]
            },
            [add_tool],
        )


def test_parse_multiple_tool_calls(add_tool):
    result = ToolSelectionParser.parse(
        {
            "tool_calls": [
                {
                    "name": "add_numbers",
                    "arguments": {"a": 10, "b": 20},
                },
                {
                    "name": "add_numbers",
                    "arguments": {"a": 30, "b": 40},
                },
            ]
        },
        [add_tool],
    )

    assert len(result.tool_calls) == 2
    assert result.tool_calls[0].arguments["a"] == 10
    assert result.tool_calls[1].arguments["b"] == 40
