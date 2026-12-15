
import json

import pytest

from aura.agents.multi_step_reasoning import (
    MultiStepPlan,
    MultiStepReasoner,
    ReasoningStep,
)
from aura.tools.tool_schema import ToolSchema


class MockLLMService:
    def __init__(self, response):
        self.response = response
        self.last_call = None

    def generate_response(self, provider_name, model_name, prompt):
        self.last_call = (provider_name, model_name, prompt)
        return self.response


@pytest.fixture
def tools():
    return [
        ToolSchema(
            name="get_weather",
            description="Get weather information",
            parameters={
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                },
                "required": ["city"],
            },
        ),
        ToolSchema(
            name="create_report",
            description="Create a weather report",
            parameters={
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                },
                "required": ["city"],
            },
        ),
    ]


def test_create_ordered_multi_step_plan(tools):
    response = json.dumps({
        "explanation": "Get weather and then create a report.",
        "steps": [
            {
                "tool_name": "get_weather",
                "arguments": {"city": "Hyderabad"},
            },
            {
                "tool_name": "create_report",
                "arguments": {"city": "Hyderabad"},
            },
        ],
    })

    plan = MultiStepReasoner.parse_plan(response, tools)

    assert len(plan.steps) == 2
    assert plan.steps[0].tool_name == "get_weather"
    assert plan.steps[1].tool_name == "create_report"


def test_parse_empty_plan(tools):
    plan = MultiStepReasoner.parse_plan(
        '{"explanation": "No tools needed", "steps": []}',
        tools,
    )

    assert plan.steps == ()


def test_preserve_plan_explanation(tools):
    plan = MultiStepReasoner.parse_plan(
        '{"explanation": "Check weather first", "steps": []}',
        tools,
    )

    assert plan.explanation == "Check weather first"


def test_reject_invalid_json(tools):
    with pytest.raises(ValueError):
        MultiStepReasoner.parse_plan("invalid JSON", tools)


def test_reject_unknown_tool(tools):
    response = json.dumps({
        "steps": [
            {"tool_name": "unknown_tool", "arguments": {}}
        ]
    })

    with pytest.raises(ValueError):
        MultiStepReasoner.parse_plan(response, tools)


def test_reject_missing_required_arguments(tools):
    response = json.dumps({
        "steps": [
            {"tool_name": "get_weather", "arguments": {}}
        ]
    })

    with pytest.raises(ValueError):
        MultiStepReasoner.parse_plan(response, tools)


def test_reject_unexpected_arguments(tools):
    response = json.dumps({
        "steps": [
            {
                "tool_name": "get_weather",
                "arguments": {
                    "city": "Hyderabad",
                    "country": "India",
                },
            }
        ]
    })

    with pytest.raises(ValueError):
        MultiStepReasoner.parse_plan(response, tools)


def test_reject_non_string_response(tools):
    with pytest.raises(TypeError):
        MultiStepReasoner.parse_plan({}, tools)


def test_create_plan_uses_selected_provider(tools):
    response = json.dumps({
        "explanation": "Get weather first.",
        "steps": [
            {
                "tool_name": "get_weather",
                "arguments": {"city": "Hyderabad"},
            }
        ],
    })

    service = MockLLMService(response)
    reasoner = MultiStepReasoner(service)

    plan = reasoner.create_plan(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather for Hyderabad",
        tools,
    )

    assert len(plan.steps) == 1
    assert service.last_call[0] == "ollama"
    assert service.last_call[1] == "qwen2.5:1.5b"


def test_prompt_contains_available_tools(tools):
    prompt = MultiStepReasoner.build_prompt(
        "Get weather and create a report",
        tools,
    )

    assert "get_weather" in prompt
    assert "create_report" in prompt


def test_reject_empty_user_request(tools):
    with pytest.raises(ValueError):
        MultiStepReasoner.build_prompt("", tools)


def test_reasoning_step_rejects_empty_tool_name():
    with pytest.raises(ValueError):
        ReasoningStep("", {})


def test_reasoning_step_rejects_invalid_arguments():
    with pytest.raises(TypeError):
        ReasoningStep("get_weather", [])


def test_plan_rejects_invalid_steps():
    with pytest.raises(TypeError):
        MultiStepPlan(steps=("invalid",))


def test_reject_non_list_tools():
    with pytest.raises(TypeError):
        MultiStepReasoner.build_prompt("Test request", "invalid")
