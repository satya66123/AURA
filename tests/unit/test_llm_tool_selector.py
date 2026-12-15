
import json

import pytest

from aura.agents.llm_tool_selector import LLMToolSelector
from aura.tools.tool_schema import ToolSchema


class MockLLMService:
    def __init__(self, response):
        self.response = response
        self.last_call = None

    def generate_response(self, provider_name, model_name, prompt):
        self.last_call = (provider_name, model_name, prompt)
        return self.response


@pytest.fixture
def available_tools():
    return [
        ToolSchema(
            name="add_numbers",
            description="Add two numbers",
            parameters={
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        ),
        ToolSchema(
            name="greet_user",
            description="Greet a user",
            parameters={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                },
                "required": ["name"],
            },
        ),
    ]


def test_llm_selects_tool(available_tools):
    response = json.dumps({
        "tool_calls": [
            {
                "name": "add_numbers",
                "arguments": {"a": 10, "b": 20},
            }
        ],
        "content": None,
    })

    service = MockLLMService(response)
    selector = LLMToolSelector(service)

    result = selector.select_tool(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        available_tools,
    )

    assert result.has_tool_calls is True
    assert result.tool_calls[0].name == "add_numbers"
    assert result.tool_calls[0].arguments == {"a": 10, "b": 20}


def test_llm_returns_no_tool_calls(available_tools):
    service = MockLLMService(
        '{"tool_calls": [], "content": "Hello!"}'
    )
    selector = LLMToolSelector(service)

    result = selector.select_tool(
        "ollama",
        "qwen2.5:1.5b",
        "Say hello",
        available_tools,
    )

    assert result.has_tool_calls is False
    assert result.content == "Hello!"


def test_llm_selects_multiple_tools(available_tools):
    service = MockLLMService(json.dumps({
        "tool_calls": [
            {"name": "add_numbers", "arguments": {"a": 2, "b": 3}},
            {"name": "greet_user", "arguments": {"name": "AURA"}},
        ],
        "content": None,
    }))

    selector = LLMToolSelector(service)

    result = selector.select_tool(
        "ollama",
        "qwen2.5:1.5b",
        "Add numbers and greet AURA",
        available_tools,
    )

    assert len(result.tool_calls) == 2


def test_llm_unknown_tool_is_rejected(available_tools):
    service = MockLLMService(
        '{"tool_calls": [{"name": "unknown", "arguments": {}}]}'
    )
    selector = LLMToolSelector(service)

    with pytest.raises(ValueError):
        selector.select_tool(
            "ollama", "qwen2.5:1.5b", "Use a tool", available_tools
        )


def test_llm_missing_required_argument_is_rejected(available_tools):
    service = MockLLMService(
        '{"tool_calls": [{"name": "add_numbers", "arguments": {"a": 10}}]}'
    )
    selector = LLMToolSelector(service)

    with pytest.raises(ValueError):
        selector.select_tool(
            "ollama", "qwen2.5:1.5b", "Add numbers", available_tools
        )


def test_invalid_json_response_is_rejected(available_tools):
    service = MockLLMService("This is not JSON")
    selector = LLMToolSelector(service)

    with pytest.raises(ValueError):
        selector.select_tool(
            "ollama", "qwen2.5:1.5b", "Add numbers", available_tools
        )


def test_non_string_response_is_rejected(available_tools):
    service = MockLLMService({"tool_calls": []})
    selector = LLMToolSelector(service)

    with pytest.raises(TypeError):
        selector.select_tool(
            "ollama", "qwen2.5:1.5b", "Add numbers", available_tools
        )


def test_empty_user_request_is_rejected(available_tools):
    with pytest.raises(ValueError):
        LLMToolSelector.build_prompt("", available_tools)


def test_prompt_contains_tool_definitions(available_tools):
    prompt = LLMToolSelector.build_prompt(
        "Add two numbers",
        available_tools,
    )

    assert "add_numbers" in prompt
    assert "greet_user" in prompt
    assert "Add two numbers" in prompt


def test_llm_service_receives_selected_provider_and_model(available_tools):
    service = MockLLMService('{"tool_calls": [], "content": "Done"}')
    selector = LLMToolSelector(service)

    selector.select_tool(
        "ollama",
        "qwen2.5:1.5b",
        "Say hello",
        available_tools,
    )

    assert service.last_call[0] == "ollama"
    assert service.last_call[1] == "qwen2.5:1.5b"
