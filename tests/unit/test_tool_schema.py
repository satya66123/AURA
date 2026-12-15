
import pytest

from aura.tools.tool_schema import ToolSchema


@pytest.fixture
def valid_schema():
    return ToolSchema(
        name="add_numbers",
        description="Add two numbers together.",
        parameters={
            "type": "object",
            "properties": {
                "a": {
                    "type": "number",
                    "description": "First number",
                },
                "b": {
                    "type": "number",
                    "description": "Second number",
                },
            },
            "required": ["a", "b"],
        },
    )


def test_create_valid_tool_schema(valid_schema):
    assert valid_schema.name == "add_numbers"
    assert valid_schema.description == "Add two numbers together."


def test_convert_schema_to_dictionary(valid_schema):
    result = valid_schema.to_dict()

    assert result["name"] == "add_numbers"
    assert result["parameters"]["required"] == ["a", "b"]


def test_reject_empty_tool_name():
    with pytest.raises(ValueError):
        ToolSchema(
            name="",
            description="Test tool",
            parameters={"type": "object", "properties": {}},
        )


def test_reject_invalid_tool_name():
    with pytest.raises(ValueError):
        ToolSchema(
            name="add numbers!",
            description="Test tool",
            parameters={"type": "object", "properties": {}},
        )


def test_reject_empty_description():
    with pytest.raises(ValueError):
        ToolSchema(
            name="test_tool",
            description=" ",
            parameters={"type": "object", "properties": {}},
        )


def test_reject_non_dictionary_parameters():
    with pytest.raises(TypeError):
        ToolSchema(
            name="test_tool",
            description="Test tool",
            parameters=[],
        )


def test_reject_invalid_parameter_type():
    with pytest.raises(ValueError):
        ToolSchema(
            name="test_tool",
            description="Test tool",
            parameters={"type": "string", "properties": {}},
        )


def test_reject_required_parameter_not_defined():
    with pytest.raises(ValueError):
        ToolSchema(
            name="test_tool",
            description="Test tool",
            parameters={
                "type": "object",
                "properties": {"a": {"type": "number"}},
                "required": ["b"],
            },
        )
