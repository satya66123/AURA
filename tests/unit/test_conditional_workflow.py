
import pytest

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
def workflow(runner):
    return ConditionalToolWorkflow(runner)


@pytest.fixture
def previous_result():
    return ToolResult(
        tool_name="check_value",
        content='{"value": 20}',
    )


def test_execute_when_condition_is_true(workflow, runner, previous_result):
    condition = ToolCondition("value", "greater_than", 10)

    result = workflow.execute(
        "next_tool",
        {},
        condition,
        previous_result,
    )

    assert result is not None
    assert result.is_error is False
    assert len(runner.calls) == 1


def test_skip_when_condition_is_false(workflow, runner, previous_result):
    condition = ToolCondition("value", "greater_than", 30)

    result = workflow.execute(
        "next_tool",
        {},
        condition,
        previous_result,
    )

    assert result is None
    assert len(runner.calls) == 0


def test_equals_condition(previous_result):
    condition = ToolCondition("value", "equals", 20)

    assert condition.evaluate(previous_result) is True


def test_not_equals_condition(previous_result):
    condition = ToolCondition("value", "not_equals", 10)

    assert condition.evaluate(previous_result) is True


def test_greater_than_condition(previous_result):
    condition = ToolCondition("value", "greater_than", 15)

    assert condition.evaluate(previous_result) is True


def test_less_than_condition(previous_result):
    condition = ToolCondition("value", "less_than", 30)

    assert condition.evaluate(previous_result) is True


def test_contains_condition():
    result = ToolResult(
        tool_name="get_items",
        content='{"items": ["Python", "MCP"]}',
    )

    condition = ToolCondition("items", "contains", "MCP")

    assert condition.evaluate(result) is True


def test_error_result_makes_condition_false():
    result = ToolResult(
        tool_name="failed_tool",
        content="Execution failed",
        is_error=True,
    )

    condition = ToolCondition("value", "equals", 20)

    assert condition.evaluate(result) is False


def test_invalid_operator():
    with pytest.raises(ValueError):
        ToolCondition("value", "invalid", 10)


def test_empty_result_key():
    with pytest.raises(ValueError):
        ToolCondition("", "equals", 10)


def test_reject_invalid_previous_result():
    condition = ToolCondition("value", "equals", 20)

    with pytest.raises(TypeError):
        condition.evaluate("invalid")


def test_reject_invalid_tool_runner():
    with pytest.raises(TypeError):
        ConditionalToolWorkflow("invalid")


def test_tool_execution_error_is_processed(workflow, runner, previous_result):
    def failing_runner(tool_name, arguments):
        raise RuntimeError("Execution failed")

    failing_workflow = ConditionalToolWorkflow(failing_runner)
    condition = ToolCondition("value", "equals", 20)

    result = failing_workflow.execute(
        "next_tool",
        {},
        condition,
        previous_result,
    )

    assert result is not None
    assert result.is_error is True
    assert result.content == "Execution failed"


def test_reject_invalid_arguments(workflow, previous_result):
    condition = ToolCondition("value", "equals", 20)

    with pytest.raises(TypeError):
        workflow.execute(
            "next_tool",
            "invalid",
            condition,
            previous_result,
        )
