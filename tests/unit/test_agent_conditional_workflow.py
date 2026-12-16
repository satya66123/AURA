
import pytest

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.conditional_workflow import (
    ConditionalToolWorkflow,
    ToolCondition,
)
from aura.tools.tool_result import ToolResult


class MockToolRunner:
    def __init__(self):
        self.calls = []

    def __call__(self, tool_name, arguments):
        self.calls.append((tool_name, arguments))
        return {"status": "executed"}


@pytest.fixture
def runner():
    return MockToolRunner()


@pytest.fixture
def agent(runner):
    workflow = ConditionalToolWorkflow(runner)

    return AIAgent(
        config=AgentConfig(
            name="AURA",
            description="AI Unified Reasoning Assistant",
        ),
        conditional_workflow=workflow,
    )


@pytest.fixture
def previous_result():
    return ToolResult(
        tool_name="check_value",
        content='{"value": 20}',
    )


def test_agent_executes_tool_when_condition_is_true(
    agent, runner, previous_result
):
    condition = ToolCondition("value", "greater_than", 10)

    result = agent.execute_conditional_request(
        "next_tool",
        {"input": "test"},
        condition,
        previous_result,
    )

    assert result is not None
    assert result.is_error is False
    assert len(runner.calls) == 1


def test_agent_skips_tool_when_condition_is_false(
    agent, runner, previous_result
):
    condition = ToolCondition("value", "greater_than", 30)

    result = agent.execute_conditional_request(
        "next_tool",
        {},
        condition,
        previous_result,
    )

    assert result is None
    assert len(runner.calls) == 0


def test_agent_requires_conditional_workflow():
    agent = AIAgent(
        config=AgentConfig(
            name="AURA",
            description="AI assistant",
        )
    )

    condition = ToolCondition("value", "equals", 20)

    previous = ToolResult(
        tool_name="check",
        content='{"value": 20}',
    )

    with pytest.raises(RuntimeError):
        agent.execute_conditional_request(
            "next_tool",
            {},
            condition,
            previous,
        )


def test_agent_rejects_invalid_condition(
    agent, previous_result
):
    with pytest.raises(TypeError):
        agent.execute_conditional_request(
            "next_tool",
            {},
            "invalid",
            previous_result,
        )


def test_agent_rejects_invalid_previous_result(agent):
    condition = ToolCondition("value", "equals", 20)

    with pytest.raises(TypeError):
        agent.execute_conditional_request(
            "next_tool",
            {},
            condition,
            "invalid",
        )


def test_agent_status_reports_conditional_workflow(agent):
    status = agent.get_status()

    assert status["conditional_workflow_configured"] is True
