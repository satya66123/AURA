
import pytest

from aura.agents.sequential_workflow import SequentialToolWorkflow
from aura.tools.tool_selection import (
    ToolCall,
    ToolSelectionResult,
)


class MockToolRunner:
    def __init__(self):
        self.execution_order = []

    def __call__(self, tool_name, arguments):
        self.execution_order.append(tool_name)

        if tool_name == "step_one":
            return {"value": 10}

        if tool_name == "step_two":
            return {"value": 20}

        if tool_name == "step_three":
            return {"value": 30}

        if tool_name == "failing_tool":
            raise RuntimeError("Execution failed")

        return {"status": "completed"}


@pytest.fixture
def runner():
    return MockToolRunner()


@pytest.fixture
def workflow(runner):
    return SequentialToolWorkflow(runner)


def test_execute_single_tool(workflow, runner):
    selection = ToolSelectionResult(
        tool_calls=(ToolCall("step_one", {}),)
    )

    results = workflow.execute(selection)

    assert len(results) == 1
    assert results[0].tool_name == "step_one"
    assert results[0].is_error is False
    assert runner.execution_order == ["step_one"]


def test_execute_multiple_tools_in_order(workflow, runner):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("step_one", {}),
            ToolCall("step_two", {}),
            ToolCall("step_three", {}),
        )
    )

    results = workflow.execute(selection)

    assert len(results) == 3
    assert runner.execution_order == [
        "step_one",
        "step_two",
        "step_three",
    ]


def test_preserve_each_tool_result(workflow):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("step_one", {}),
            ToolCall("step_two", {}),
        )
    )

    results = workflow.execute(selection)

    assert results[0].content == '{"value": 10}'
    assert results[1].content == '{"value": 20}'


def test_stop_after_tool_failure(workflow, runner):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("step_one", {}),
            ToolCall("failing_tool", {}),
            ToolCall("step_three", {}),
        )
    )

    results = workflow.execute(selection)

    assert len(results) == 2
    assert results[1].is_error is True
    assert runner.execution_order == [
        "step_one",
        "failing_tool",
    ]


def test_empty_selection_returns_empty_results(workflow):
    selection = ToolSelectionResult(tool_calls=())

    assert workflow.execute(selection) == ()


def test_reject_invalid_selection(workflow):
    with pytest.raises(TypeError):
        workflow.execute("invalid")


def test_reject_invalid_runner():
    with pytest.raises(TypeError):
        SequentialToolWorkflow("invalid")


def test_execute_independent_of_tool_names(workflow, runner):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("custom_tool_a", {}),
            ToolCall("custom_tool_b", {}),
        )
    )

    results = workflow.execute(selection)

    assert len(results) == 2
    assert runner.execution_order == [
        "custom_tool_a",
        "custom_tool_b",
    ]
